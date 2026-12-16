import importlib.util
import io
import json
from pathlib import Path
import tarfile
import tempfile
import unittest

spec = importlib.util.spec_from_file_location('update_modules', Path(__file__).resolve().parents[1] / 'scripts/update_modules.py')
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


class ModuleCatalogTests(unittest.TestCase):
    helper_path = 'misp_modules/lib/network_acl.py'
    helper_source = '''raise RuntimeError("helpers must not be executed")
def module_info(name, slug, description, references):
    """Return shared export metadata."""
    return {"name": name, "description": description, "references": references,
            "module-type": ["export"], "version": "1.0",
            "features": f"See documentation/export_mod/{slug}.md"}
'''
    helper_module = '''from misp_modules.lib import network_acl as acl
moduleinfo = acl.module_info("Cisco ASA ACL Export", "cisco_asa_export", "Export ACL entries.", ["https://example.org/asa"])
'''

    def source(self, name='Test'):
        return 'import nonexistent_dependency\nmoduleinfo = ' + repr({'name': name, 'description': 'An enrichment', 'logo': 'test.png', 'requirements': ['api key']}) + '\nmispattributes = {"input": ["ip-src"]}\n'

    def test_all_categories_and_helpers(self):
        groups = {'expansion', 'import_mod', 'export_mod', 'action_mod', 'gathering'}
        files = {f'misp_modules/modules/{group}/test.py': self.source() for group in groups}
        files['misp_modules/modules/expansion/_helper.py'] = 'raise RuntimeError()'
        files['misp_modules/modules/gathering/__init__.py'] = 'raise RuntimeError()'
        data = m.catalog(files, {'test.png'}, 'a' * 40)
        self.assertEqual(data['count'], 5)
        self.assertEqual({x['category'] for x in data['modules']}, groups)
        self.assertTrue(all('/' + 'a' * 40 + '/' in x['logo'] for x in data['modules']))
        self.assertEqual(data['modules'][0]['attributes']['input'], ['ip-src'])

    def test_gathering_introspection_is_read_without_execution(self):
        path = 'misp_modules/modules/gathering/example.py'
        source = '''from misp_modules.lib.gathering import CONTRACT_VERSION
raise RuntimeError("module must not be executed")
moduleinfo = {"name": "Example gathering", "module-type": ["gathering"]}
PARAMETERS = {"type": "object", "properties": {"since": {"type": "string"}}}
def introspection():
    """Describe the feed and accepted parameters."""
    return {"input": [], "output": ["MISP feed"], "gathering_version": CONTRACT_VERSION, "parameters": PARAMETERS}
'''
        files = {path: source, 'misp_modules/lib/gathering.py': 'CONTRACT_VERSION = 2'}
        data = m.catalog(files, set(), 'a' * 40)
        module = data['modules'][0]
        self.assertEqual(module['id'], 'gathering/example')
        self.assertTrue(module['source'].endswith(path))
        self.assertEqual(module['attributes'], {
            'input': [], 'output': ['MISP feed'], 'gathering_version': 2,
            'parameters': {'type': 'object', 'properties': {'since': {'type': 'string'}}},
        })
        page = m.render(data)
        self.assertIn('<option value="gathering">Gathering (1)</option>', page)
        self.assertIn('data-type="gathering"', page)
        self.assertIn('<span class="module-badge">Gathering</span>', page)
        self.assertIn('<dt>Output</dt><dd>MISP feed</dd>', page)

        dynamic = source.replace('return {"input"', 'side_effect()\n    return {"input"')
        self.assertIn('computed dynamically', m.metadata(dynamic, path, files)[1]['note'])
        self.assertEqual(m.metadata(dynamic + '\nmispattributes = {"output": ["feed"]}', path, files)[1],
                         {'output': ['feed']})

    def test_code_is_never_executed_and_dynamic_metadata_fails(self):
        with self.assertRaisesRegex(ValueError, 'non-literal'):
            m.metadata('moduleinfo = dict(name="Test")', 'test.py')
        with self.assertRaisesRegex(ValueError, 'missing moduleinfo'):
            m.metadata('raise RuntimeError("do not execute")', 'test.py')
        self.assertEqual(m.metadata(self.source(), 'test.py')[0]['name'], 'Test')

    def test_constants_fstrings_and_typed_declarations(self):
        source = 'LABEL = "QR"\nTYPES = {"ip-src": "IP"}\nmoduleinfo: dict = {"name": f"{LABEL} lookup", "description": "Test"}\nmispattributes = {"input": list(TYPES.keys())}'
        info, attrs = m.metadata(source, 'typed.py')
        self.assertEqual(info['name'], 'QR lookup')
        self.assertEqual(attrs['input'], ['ip-src'])
        info, attrs = m.metadata('MODULE_INFO = {"name": "QR"}\ndef version():\n    return MODULE_INFO', 'qr.py')
        self.assertEqual(info['name'], 'QR')

    def test_optional_dynamic_attributes_are_explicit(self):
        info, attrs = m.metadata(self.source() + '\nmispattributes = {"input": get_types()}\n', 'dynamic.py')
        self.assertIn('computed dynamically', attrs['note'])
        self.assertEqual(info['name'], 'Test')

    def test_imported_metadata_helper_is_read_without_execution(self):
        files = {self.helper_path: self.helper_source,
                 'misp_modules/modules/export_mod/cisco_asa_export.py': self.helper_module}
        data = m.catalog(files, set(), 'a' * 40)
        self.assertEqual(data['count'], 1)
        info = data['modules'][0]['metadata']
        self.assertEqual(info['name'], 'Cisco ASA ACL Export')
        self.assertEqual(info['description'], 'Export ACL entries.')
        self.assertEqual(info['references'], ['https://example.org/asa'])
        self.assertEqual(info['module-type'], ['export'])
        self.assertEqual(info['version'], '1.0')
        self.assertEqual(info['features'], 'See documentation/export_mod/cisco_asa_export.md')
        direct = self.helper_module.replace('from misp_modules.lib import network_acl as acl',
                                          'from misp_modules.lib.network_acl import module_info as info').replace('acl.module_info(', 'info(')
        self.assertEqual(m.metadata(direct, 'direct.py', files)[0], info)

    def test_dynamic_metadata_helpers_still_fail(self):
        helpers = [
            self.helper_source.replace('return {', 'print("side effect")\n    return {'),
            self.helper_source.replace('return {', 'return unknown_call() or {'),
            self.helper_source.replace('def module_info', '@unknown_decorator\ndef module_info'),
            self.helper_source.replace('description, references', 'description, references=None'),
            self.helper_source.replace('"name": name', '"name": name.upper()'),
        ]
        for helper in helpers:
            with self.subTest(helper=helper), self.assertRaisesRegex(ValueError, 'non-literal moduleinfo'):
                m.metadata(self.helper_module, 'unsafe.py', {self.helper_path: helper})
        for source in (self.helper_module, self.helper_module.replace(', ["https://example.org/asa"]', '')):
            with self.subTest(source=source), self.assertRaisesRegex(ValueError, 'non-literal moduleinfo'):
                m.metadata(source, 'missing.py', {} if source == self.helper_module else {self.helper_path: self.helper_source})

    def test_ransomlook_metadata_uses_sibling_helper(self):
        helper_path = 'misp_modules/modules/expansion/_ransomlook.py'
        module_path = 'misp_modules/modules/expansion/ransomlook_actor.py'
        helper = '''raise RuntimeError("helper must not be executed")
NAME_TYPES = ("text", "freetext", "threat-actor")
_REFERENCES = ["https://www.ransomlook.io/", "https://www.ransomlook.io/doc/"]
def module_info(name):
    return {"name": name, "references": _REFERENCES.copy(), "module-type": ["expansion"]}
'''
        source = '''from . import _ransomlook
_REFERENCES = ["caller value"]
mispattributes = {"input": list(_ransomlook.NAME_TYPES)}
moduleinfo = _ransomlook.module_info("RansomLook Actor Lookup")
'''
        files = {helper_path: helper, module_path: source}
        data = m.catalog(files, set(), None)
        self.assertEqual(data['count'], 1)
        module = data['modules'][0]
        self.assertEqual(module['name'], 'RansomLook Actor Lookup')
        self.assertEqual(module['metadata']['references'], ['https://www.ransomlook.io/', 'https://www.ransomlook.io/doc/'])
        self.assertEqual(module['attributes']['input'], ['text', 'freetext', 'threat-actor'])

        files[helper_path] = helper.replace('_REFERENCES.copy()', '_REFERENCES.copy(unknown_call())')
        with self.assertRaisesRegex(ValueError, 'non-literal moduleinfo'):
            m.catalog(files, set(), None)

    def test_domaintools_iris_metadata(self):
        library = '''import nonexistent_dependency
raise RuntimeError("library must not be executed")
REFERENCE = "https://github.com/DomainTools/domaintools_misp"
PIVOT_MAP = {"domain": "domain", "hostname": "nameserver_host", "ip-src": "ip"}
def enrich(q, mode):
    raise RuntimeError("handler must not be executed")
'''
        template = '''from misp_modules.lib.domaintools_iris import PIVOT_MAP, REFERENCE, enrich
mispattributes = {"input": list(PIVOT_MAP) if "MODE" == "pivot" else ["domain"], "format": "misp_standard"}
moduleconfig = ["username", "api_key", "results_limit"] + (["guided_pivot_threshold"] if "MODE" == "pivot" else [])
moduleinfo = {
    "name": "DomainTools Iris MODE",
    "module-type": ["expansion"] + ([] if "MODE" == "pivot" else ["hover"]),
    "references": [REFERENCE],
    "input": ", ".join(mispattributes["input"]),
}
'''
        files = {'misp_modules/lib/domaintools_iris.py': library}
        for mode in ('enrich', 'investigate', 'pivot'):
            files[f'misp_modules/modules/expansion/domaintools_iris_{mode}.py'] = template.replace('MODE', mode)
        data = m.catalog(files, set(), None)
        self.assertEqual(data['count'], 3)
        for module in data['modules']:
            pivot = module['slug'].endswith('pivot')
            info = module['metadata']
            self.assertEqual(info['module-type'], ['expansion'] if pivot else ['expansion', 'hover'])
            self.assertEqual(info['references'], ['https://github.com/DomainTools/domaintools_misp'])
            self.assertEqual(info['input'], 'domain, hostname, ip-src' if pivot else 'domain')
            self.assertEqual(module['attributes']['input'], ['domain', 'hostname', 'ip-src'] if pivot else ['domain'])

    def test_imported_constants_use_snapshot_and_aliases(self):
        source = '''from misp_modules.lib.domaintools_iris import REFERENCE as ref
moduleinfo = {"references": [ref]}
'''
        path = 'misp_modules/lib/domaintools_iris.py'
        info, _ = m.metadata(source, 'alias.py', {path: 'BASE = "https://example.org"\nREFERENCE: str = BASE + "/iris"'})
        self.assertEqual(info['references'], ['https://example.org/iris'])
        for files in ({}, {path: 'REFERENCE = unknown_call()'}):
            with self.subTest(files=files), self.assertRaisesRegex(ValueError, 'non-literal moduleinfo'):
                m.metadata(source, 'unresolved.py', files)

    def test_cortex_xdr_metadata_uses_module_alias_constants(self):
        library = '''import nonexistent_dependency
raise RuntimeError("library must not be executed")
AUTH_REFERENCE = "https://example.org/auth"
IOC_REFERENCE = "https://example.org/iocs"
HASH_LENGTHS = {"md5": 32, "sha256": 64}
INPUT_TYPES = [*HASH_LENGTHS, "domain", "hostname", "ip-src", "ip-dst"]
CONFIG = ["url", "api_key"]
'''
        template = '''from misp_modules.lib import cortex_xdr as xdr
moduleinfo = {"name": "Cortex XDR", "references": [xdr.AUTH_REFERENCE, xdr.IOC_REFERENCE]}
mispattributes = {"input": xdr.INPUT_TYPES, "format": "misp_standard"}
moduleconfig = [*xdr.CONFIG, "limit"]
'''
        files = {'misp_modules/lib/cortex_xdr.py': library}
        for group, slug in (('action_mod', 'cortex_xdr_ioc_publish'), ('expansion', 'cortex_xdr_ioc_lookup')):
            files[f'misp_modules/modules/{group}/{slug}.py'] = template
        data = m.catalog(files, set(), 'a' * 40)
        self.assertEqual(data['count'], 2)
        for module in data['modules']:
            self.assertEqual(module['metadata']['references'], ['https://example.org/auth', 'https://example.org/iocs'])
            self.assertEqual(module['attributes']['input'], ['md5', 'sha256', 'domain', 'hostname', 'ip-src', 'ip-dst'])
        unaliased = template.replace('cortex_xdr as xdr', 'cortex_xdr').replace('xdr.', 'cortex_xdr.')
        self.assertEqual(m.metadata(unaliased, 'unaliased.py', files), m.metadata(template, 'aliased.py', files))

    def test_module_alias_access_does_not_evaluate_arbitrary_attributes(self):
        path = 'misp_modules/lib/cortex_xdr.py'
        prefix = 'from misp_modules.lib import cortex_xdr as xdr\n'
        for expression in ('xdr.MISSING', 'xdr.DYNAMIC', 'xdr.__dict__', 'xdr.AUTH_REFERENCE.upper()',
                           'xdr.AUTH_REFERENCE.__class__', 'unknown.AUTH_REFERENCE', 'xdr.helper()'):
            with self.subTest(expression=expression), self.assertRaisesRegex(ValueError, 'non-literal moduleinfo'):
                m.metadata(prefix + 'moduleinfo = {"references": [' + expression + ']}', 'unsafe.py',
                           {path: 'AUTH_REFERENCE = "https://example.org/auth"\nDYNAMIC = unknown_call()'})
        for files in ({}, {path: 'AUTH_REFERENCE = unknown_call()'}):
            with self.subTest(files=files), self.assertRaisesRegex(ValueError, 'non-literal moduleinfo'):
                m.metadata(prefix + 'moduleinfo = {"references": [xdr.AUTH_REFERENCE]}', 'missing.py', files)
        with self.assertRaisesRegex(ValueError, 'non-literal moduleinfo'):
            m.metadata(prefix + 'xdr = {}\nmoduleinfo = {"references": [xdr.AUTH_REFERENCE]}', 'shadowed.py',
                       {path: 'AUTH_REFERENCE = "https://example.org/auth"'})

    def test_static_unpacking_and_invalid_unpacking(self):
        info, _ = m.metadata('VALUES = ["md5", "sha256"]\nmoduleinfo = {"input": (*VALUES, "domain")}', 'tuple.py')
        self.assertEqual(info['input'], ('md5', 'sha256', 'domain'))
        for expression in ('[*unknown_call()]', '[*42]', '[*None]'):
            with self.subTest(expression=expression), self.assertRaisesRegex(ValueError, 'non-literal moduleinfo'):
                m.metadata('moduleinfo = {"input": ' + expression + '}', 'unsafe.py')

    def test_static_conditionals_and_lookups(self):
        source = '''TYPES = ["domain", "hostname"]
moduleinfo = {"name": TYPES[0] if "enrich" != "pivot" else unknown_call(),
              "description": " / ".join((TYPES[0], TYPES[1]))}
'''
        info, _ = m.metadata(source, 'conditional.py')
        self.assertEqual(info, {'name': 'domain', 'description': 'domain / hostname'})
        for expression in ('unknown_call() if True else "safe"', 'unknown_call().join(["domain"])',
                           '", ".join([unknown_call()])', 'TYPES[9]', 'TYPES["domain"]',
                           '{"domain": "Domain"}["missing"]'):
            with self.subTest(expression=expression), self.assertRaisesRegex(ValueError, 'non-literal moduleinfo'):
                m.metadata('TYPES = ["domain"]\nmoduleinfo = {"name": ' + expression + '}', 'unsafe.py')

    def test_topics_are_matched_by_type_and_slug_and_counted_once(self):
        files = {
            'misp_modules/modules/expansion/test.py': self.source(),
            'misp_modules/modules/action_mod/test.py': self.source() + 'mispattributes = dynamic()\n',
            'misp_modules/modules/import_mod/test.py': self.source(),
            'documentation/topics.json': json.dumps({
                'Shared': ['expansion/test', 'action_mod/test', 'action_mod/test'],
                'Audit logs': ['action_mod/test'],
            }),
        }
        data = m.catalog(files, set(), None)
        attrs = {item['id']: item['attributes'] for item in data['modules']}
        self.assertEqual(attrs['action_mod/test']['topics'], ['Audit logs', 'Shared'])
        self.assertIn('computed dynamically', attrs['action_mod/test']['note'])
        self.assertEqual(attrs['expansion/test'], {'input': ['ip-src'], 'topics': ['Shared']})
        self.assertNotIn('topics', attrs['import_mod/test'])
        page = m.render(data)
        self.assertIn('<option value="Shared">Shared (2)</option>', page)
        self.assertIn('<li>Audit logs</li><li>Shared</li>', page)
        self.assertEqual(page.count('<li>Shared</li>'), 2)
        self.assertEqual(page.count('class="module-card"'), 3)

    def test_static_topic_fallback_and_escaping(self):
        path = 'misp_modules/modules/expansion/test.py'
        self.assertNotIn('class="module-topic"', m.render(m.catalog({path: self.source()}, set(), None)))
        source = self.source() + 'mispattributes = {"topics": ["A & <B> {{test}}"]}\n'
        page = m.render(m.catalog({path: source}, set(), None))
        label = 'A &amp; &lt;B&gt; &#123;&#123;test&#125;&#125;'
        self.assertIn(f'<li>{label}</li>', page)
        self.assertIn(f'<option value="{label}">{label} (1)</option>', page)
        self.assertIn(f'&quot;topics&quot;: [&quot;{label}&quot;]', page)

    def test_invalid_topics_fail(self):
        path = 'misp_modules/modules/expansion/test.py'
        for registry in ([], {'': ['expansion/test']}, {'Logs': 'expansion/test'}, {'Logs': [None]}):
            with self.subTest(registry=registry), self.assertRaisesRegex(ValueError, 'topics.json'):
                m.catalog({path: self.source(), 'documentation/topics.json': json.dumps(registry)}, set(), None)
        with self.assertRaisesRegex(ValueError, 'invalid topics'):
            m.catalog({path: self.source() + 'mispattributes = {"topics": "Logs"}'}, set(), None)

    def test_directory_snapshot_includes_metadata_helpers(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            m.write(root / 'documentation/topics.json', '{"Firewalls": ["export_mod/cisco_asa_export"]}')
            for path, source in {self.helper_path: self.helper_source,
                                 'misp_modules/modules/export_mod/cisco_asa_export.py': self.helper_module}.items():
                m.write(root / path, source)
            files, logos, revision = m.load_source(root)
            self.assertIn(self.helper_path, files)
            self.assertEqual(m.catalog(files, logos, revision)['modules'][0]['attributes']['topics'], ['Firewalls'])

    def test_html_and_hugo_are_escaped(self):
        data = m.catalog({'misp_modules/modules/expansion/test.py': self.source('<script>{{ dangerous }}</script>')}, set(), None)
        page = m.render(data)
        self.assertNotIn('<script>', page)
        self.assertNotIn('{{ dangerous }}', page)
        self.assertIn('&lt;script&gt;', page)
        self.assertEqual(data['modules'][0]['logo'], '')

    def test_missing_logo_and_path_traversal_fall_back(self):
        source = self.source().replace('test.png', '../test.png')
        data = m.catalog({'misp_modules/modules/expansion/test.py': source}, {'../test.png'}, 'b' * 40)
        self.assertEqual(data['modules'][0]['logo'], '')

    def test_archives_with_or_without_wrapper(self):
        for prefix in ('', 'misp-modules-snapshot/'):
            with self.subTest(prefix=prefix), tempfile.TemporaryDirectory() as tmp:
                path = Path(tmp) / 'snapshot.tar.gz'
                with tarfile.open(path, 'w:gz') as archive:
                    for name, source in {self.helper_path: self.helper_source,
                                         'documentation/topics.json': '{"Firewalls": ["export_mod/cisco_asa_export"]}',
                                         'misp_modules/modules/export_mod/cisco_asa_export.py': self.helper_module}.items():
                        raw = source.encode()
                        member = tarfile.TarInfo(prefix + name)
                        member.size = len(raw)
                        archive.addfile(member, io.BytesIO(raw))
                files, logos, revision = m.load_source(path)
                self.assertIn(self.helper_path, files)
                self.assertEqual(m.catalog(files, logos, revision)['modules'][0]['attributes']['topics'], ['Firewalls'])

    def test_determinism_and_no_timestamp_churn(self):
        files = {'misp_modules/modules/expansion/test.py': self.source()}
        self.assertEqual(m.render(m.catalog(files, set(), None)), m.render(m.catalog(files, set(), None)))
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / 'data.json'
            m.write(p, json.dumps(m.catalog(files, set(), None)))
            stamp = p.stat().st_mtime_ns
            m.write(p, p.read_text())
            self.assertEqual(p.stat().st_mtime_ns, stamp)

    def test_empty_or_invalid_snapshot_fails(self):
        with self.assertRaises(ValueError):
            m.catalog({}, set(), None)
        with self.assertRaises(ValueError):
            m.catalog({'misp_modules/modules/expansion/test.py': 'moduleinfo = {}'}, set(), 'main')


if __name__ == '__main__':
    unittest.main()
