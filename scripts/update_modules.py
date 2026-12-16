#!/usr/bin/env python3
"""Generate the MISP module catalogue without importing upstream code (Python 3.9+)."""
import argparse
import ast
from collections import Counter, defaultdict
import io
import json
from pathlib import Path
import re
import subprocess
import sys
import tarfile
from urllib.parse import quote
from urllib.request import Request, urlopen

REPO = 'https://github.com/MISP/misp-modules'
TOPICS = 'documentation/topics.json'
GROUPS = {
    'expansion': 'Expansion', 'import_mod': 'Import', 'export_mod': 'Export',
    'action_mod': 'Action', 'gathering': 'Gathering',
}
LIMIT = 64 * 1024 * 1024


def fetch(url, timeout):
    with urlopen(Request(url, headers={'User-Agent': 'MISP-module-catalog/1.0'}), timeout=timeout) as response:
        if not response.geturl().startswith('https://'):
            raise ValueError('Source redirected away from HTTPS')
        raw = response.read(LIMIT + 1)
    if len(raw) > LIMIT:
        raise ValueError('Source exceeds 64 MiB')
    return raw


def load_source(source=None, ref='main', timeout=30):
    revision = None
    if source:
        root = Path(source)
        if root.is_dir():
            paths = sorted((root / 'misp_modules/modules').glob('*/*.py'))
            paths += sorted((root / 'misp_modules/lib').glob('*.py'))
            if (root / TOPICS).is_file():
                paths.append(root / TOPICS)
            files = {p.relative_to(root).as_posix(): p.read_text(encoding='utf-8') for p in paths}
            logos = {p.name for p in (root / 'documentation/logos').glob('*') if p.is_file()}
            if (root / 'REVISION').is_file():
                revision = (root / 'REVISION').read_text().strip()
            elif (root / '.git').exists():
                revision = subprocess.check_output(['git', '-C', str(root), 'rev-parse', 'HEAD'], text=True).strip()
                if subprocess.check_output(['git', '-C', str(root), 'status', '--porcelain', '--', 'misp_modules/modules', 'misp_modules/lib', 'documentation/logos', TOPICS], text=True):
                    revision = None
            return files, logos, revision
        raw = root.read_bytes()
    else:
        revision = json.loads(fetch('https://api.github.com/repos/MISP/misp-modules/commits/' + quote(ref, safe=''), timeout))['sha']
        if not re.fullmatch('[0-9a-f]{40}', revision):
            raise ValueError('Invalid upstream revision')
        raw = fetch('https://codeload.github.com/MISP/misp-modules/tar.gz/' + revision, timeout)
    if len(raw) > LIMIT:
        raise ValueError('Archive exceeds 64 MiB')
    files, logos, total = {}, set(), 0
    with tarfile.open(fileobj=io.BytesIO(raw), mode='r:gz') as archive:
        for member in archive:
            if not member.isfile():
                continue
            path = member.name.removeprefix('./')
            match = re.fullmatch(r'(?:[^/]+/)?(misp_modules/modules/[^/]+/[^/]+\.py|misp_modules/lib/[^/]+\.py|documentation/logos/[^/]+|documentation/topics\.json)', path)
            if not match:
                continue
            if '..' in path.split('/'):
                raise ValueError('Unsafe archive path')
            key = match[1]
            total += member.size
            if total > LIMIT:
                raise ValueError('Archive metadata exceeds 64 MiB')
            if key.startswith('documentation/logos/'):
                logos.add(key.rsplit('/', 1)[1])
            else:
                if key in files:
                    raise ValueError('Duplicate module path')
                files[key] = archive.extractfile(member).read().decode('utf-8-sig')
    return files, logos, revision


def literal(node, constants, functions=None):
    """Evaluate a small data-only AST subset; no arbitrary calls or attributes."""
    def read(value):
        return literal(value, constants, functions)

    if isinstance(node, ast.Name) and node.id in constants:
        return constants[node.id]
    if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
        key = node.value.id + '.' + node.attr
        if key in constants:
            return constants[key]
    if isinstance(node, (ast.List, ast.Tuple)):
        values = []
        for item in node.elts:
            if isinstance(item, ast.Starred):
                value = read(item.value)
                if not isinstance(value, (dict, list, tuple, str)):
                    raise ValueError('Unsupported metadata unpacking')
                values.extend(value)
            else:
                values.append(read(item))
        return tuple(values) if isinstance(node, ast.Tuple) else values
    if isinstance(node, ast.Dict) and all(k is not None for k in node.keys):
        return {read(k): read(v) for k, v in zip(node.keys, node.values)}
    if isinstance(node, ast.Compare) and len(node.ops) == 1:
        if isinstance(node.ops[0], (ast.Eq, ast.NotEq)):
            equal = read(node.left) == read(node.comparators[0])
            return equal if isinstance(node.ops[0], ast.Eq) else not equal
    if isinstance(node, ast.IfExp):
        return read(node.body if read(node.test) else node.orelse)
    if isinstance(node, ast.Subscript):
        value = read(node.value)
        if isinstance(value, (dict, list, tuple, str)):
            return value[read(node.slice)]
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        left, right = read(node.left), read(node.right)
        if type(left) == type(right) and isinstance(left, (str, list, tuple)):
            return left + right
    if isinstance(node, ast.JoinedStr):
        chunks = []
        for part in node.values:
            if isinstance(part, ast.Constant) and isinstance(part.value, str):
                chunks.append(part.value)
            elif isinstance(part, ast.FormattedValue) and part.conversion == -1 and part.format_spec is None:
                value = read(part.value)
                if not isinstance(value, (str, int, float)):
                    raise ValueError('Unsupported format value')
                chunks.append(str(value))
            else:
                raise ValueError('Unsupported formatted string')
        return ''.join(chunks)
    if isinstance(node, ast.Call) and not node.keywords:
        function = (functions or {}).get(ast.unparse(node.func))
        if function is not None:
            parameters, result, values = function
            if len(node.args) != len(parameters):
                raise ValueError('Invalid metadata helper arguments')
            scope = dict(values)
            scope.update(zip(parameters, (read(arg) for arg in node.args)))
            return literal(result, scope)
        if isinstance(node.func, ast.Name) and node.func.id == 'list' and len(node.args) == 1:
            return list(read(node.args[0]))
        if isinstance(node.func, ast.Attribute) and node.func.attr == 'copy' and not node.args:
            value = read(node.func.value)
            if isinstance(value, (dict, list)):
                return value.copy()
        if isinstance(node.func, ast.Attribute) and node.func.attr == 'keys' and not node.args:
            value = read(node.func.value)
            if isinstance(value, dict):
                return list(value)
        if isinstance(node.func, ast.Attribute) and node.func.attr == 'join' and len(node.args) == 1:
            separator, values = read(node.func.value), read(node.args[0])
            if isinstance(separator, str) and isinstance(values, (list, tuple)) and all(isinstance(x, str) for x in values):
                return separator.join(values)
        if isinstance(node.func, ast.Attribute) and isinstance(node.func.value, ast.Name) and node.func.value.id == 'dict' and node.func.attr == 'fromkeys' and len(node.args) == 1:
            return dict.fromkeys(read(node.args[0]))
    return ast.literal_eval(node)


def declarations(tree, constants=None, functions=None):
    """Collect statically readable top-level assignments."""
    constants = dict(constants or {})
    unresolved = set()
    for node in tree.body:
        if isinstance(node, (ast.Assign, ast.AnnAssign)):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            for target in targets:
                if isinstance(target, ast.Name):
                    for key in list(constants):
                        if key.startswith(target.id + '.'):
                            del constants[key]
                    try:
                        constants[target.id] = literal(node.value, constants, functions)
                        unresolved.discard(target.id)
                    except (ValueError, TypeError, KeyError, IndexError):
                        constants.pop(target.id, None)
                        unresolved.add(target.id)
    return constants, unresolved


def metadata_imports(tree, files, filename):
    """Read static constants and dictionary helpers from the upstream snapshot."""
    constants, functions, libraries = {}, {}, {}
    package = filename.rpartition('/')[0].replace('/', '.')
    for node in tree.body:
        if not isinstance(node, ast.ImportFrom):
            continue
        for alias in node.names:
            if node.level == 1 and package.startswith('misp_modules.modules.'):
                module = package + '.' + (node.module or alias.name)
                selected = alias.name if node.module else None
            elif node.level == 0 and node.module == 'misp_modules.lib':
                module, selected = node.module + '.' + alias.name, None
            elif node.level == 0 and node.module and node.module.startswith('misp_modules.lib.'):
                module, selected = node.module, alias.name
            else:
                continue
            source = files.get(module.replace('.', '/') + '.py')
            if source is None:
                continue
            if module not in libraries:
                library = ast.parse(source, filename=module)
                libraries[module] = library, declarations(library)[0]
            library, values = libraries[module]
            name = alias.asname or alias.name
            if selected in values:
                constants[name] = values[selected]
            if selected is None:
                constants.update({name + '.' + key: value for key, value in values.items()})
            for function in library.body:
                if not isinstance(function, ast.FunctionDef) or function.decorator_list:
                    continue
                body = function.body
                if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant) and isinstance(body[0].value.value, str):
                    body = body[1:]
                args = function.args
                if (len(body) != 1 or not isinstance(body[0], ast.Return) or not isinstance(body[0].value, ast.Dict)
                        or args.defaults or args.kwonlyargs or args.vararg or args.kwarg):
                    continue
                if selected is not None and selected != function.name:
                    continue
                key = name if selected else name + '.' + function.name
                functions[key] = ([arg.arg for arg in args.posonlyargs + args.args], body[0].value, values)
    return constants, functions


def gathering_attributes(tree, constants, functions):
    """Read a gathering module's static introspection return value."""
    for node in tree.body:
        if not isinstance(node, ast.FunctionDef) or node.name != 'introspection':
            continue
        body = node.body[1:] if ast.get_docstring(node, clean=False) is not None else node.body
        if not node.decorator_list and len(body) == 1 and isinstance(body[0], ast.Return):
            try:
                return literal(body[0].value, constants, functions)
            except (ValueError, TypeError, KeyError, IndexError):
                pass
        return {'note': 'Input/output attributes are computed dynamically; see source.'}
    return {}


def metadata(source, filename, files=None):
    """Read top-level data declarations. Never eval or import modules."""
    tree = ast.parse(source, filename=filename)
    imported, functions = metadata_imports(tree, files or {}, filename)
    constants, unresolved = declarations(tree, imported, functions)
    if 'moduleinfo' in unresolved:
        raise ValueError(f'{filename}: non-literal moduleinfo')
    info = constants.get('moduleinfo')
    if info is None:
        for function in tree.body:
            if isinstance(function, ast.FunctionDef) and function.name == 'version':
                returns = [n for n in function.body if isinstance(n, ast.Return)]
                if len(returns) == 1 and isinstance(returns[0].value, ast.Name):
                    info = constants.get(returns[0].value.id)
    if not isinstance(info, dict):
        raise ValueError(f'{filename}: missing moduleinfo')
    for field in ('name', 'description', 'logo'):
        if field in info and not isinstance(info[field], str):
            raise ValueError(f'{filename}: invalid {field}')
    attributes = constants.get('mispattributes', constants.get('MISP_ATTRIBUTES', {}))
    if 'mispattributes' in unresolved:
        attributes = {'note': 'Input/output attributes are computed dynamically; see source.'}
    elif info.get('module-type') == ['gathering'] and not {'mispattributes', 'MISP_ATTRIBUTES'}.intersection(constants):
        attributes = gathering_attributes(tree, constants, functions)
    if not isinstance(attributes, dict):
        raise ValueError(f'{filename}: invalid mispattributes')
    return info, attributes


def module_topics(files):
    """Invert the upstream introspection index, including modules with dynamic attributes."""
    registry = json.loads(files.get(TOPICS, '{}'))
    if not isinstance(registry, dict):
        raise ValueError(f'{TOPICS}: expected a topic mapping')
    by_id = defaultdict(list)
    for topic, ids in registry.items():
        if not topic.strip() or not isinstance(ids, list):
            raise ValueError(f'{TOPICS}: invalid topic entry')
        for module_id in ids:
            if not isinstance(module_id, str) or not module_id.strip():
                raise ValueError(f'{TOPICS}: invalid module identifier')
            by_id[module_id].append(topic)
    return by_id


def catalog(files, logos, revision):
    if revision is not None and not re.fullmatch('[0-9a-f]{40}', revision):
        raise ValueError('Revision must be a full commit SHA')
    by_id = module_topics(files)
    modules = []
    for path, source in sorted(files.items()):
        parts = path.split('/')
        group, filename = parts[-2:]
        if group not in GROUPS or filename.startswith('_'):
            continue
        info, attributes = metadata(source, path, files)
        slug = filename[:-3]
        module_id = group + '/' + slug
        topics = by_id.get(module_id, attributes.get('topics', []))
        if not isinstance(topics, list) or any(not isinstance(t, str) or not t.strip() for t in topics):
            raise ValueError(f'{path}: invalid topics')
        if topics:
            attributes = dict(attributes, topics=sorted(dict.fromkeys(topics), key=str.casefold))
        logo = info.get('logo', '')
        if logo and (Path(logo).name != logo or logo not in logos):
            logo = ''
        modules.append({'id': module_id, 'slug': slug, 'category': group,
                        'name': info.get('name') or slug, 'description': info.get('description') or 'See source for module details.',
                        'metadata': info, 'attributes': attributes,
                        'source': REPO + '/blob/' + (revision or 'main') + '/' + path,
                        'logo': ('https://raw.githubusercontent.com/MISP/misp-modules/' + revision + '/documentation/logos/' + quote(logo)) if logo and revision else ''})
    if not modules:
        raise ValueError('No modules found')
    modules.sort(key=lambda m: (m['name'].casefold(), m['id']))
    return {'repository': REPO, 'revision': revision, 'count': len(modules), 'modules': modules}


def escape(value):
    import html
    return html.escape(str(value), quote=True).replace('{', '&#123;').replace('}', '&#125;')


def render(data):
    e = escape
    counts = {key: sum(m['category'] == key for m in data['modules']) for key in GROUPS}
    topics = Counter(t for m in data['modules'] for t in m['attributes'].get('topics', []))
    parts = ['<!-- Generated by scripts/update_modules.py; do not edit. -->',
             '<section class="module-catalog" aria-label="MISP module catalogue">',
             '<div class="module-toolbar" hidden><label>Search modules<input type="search" class="module-search" placeholder="Name, service, topic…"></label><label>Module type<select class="module-type"><option value="">All types</option>']
    parts.extend(f'<option value="{key}">{label} ({counts[key]})</option>' for key, label in GROUPS.items())
    if topics:
        parts.append('</select></label><label>Topic<select class="module-topic"><option value="">All topics</option>')
        parts.extend(f'<option value="{e(t)}">{e(t)} ({topics[t]})</option>' for t in sorted(topics, key=str.casefold))
    parts.extend(['</select></label><button type="button" class="module-reset">Reset</button></div>',
                  f'<p class="module-count" role="status" aria-live="polite">{data["count"]} modules</p>',
                  '<noscript><p>All modules are shown. Enable JavaScript to search and filter.</p></noscript>',
                  '<div class="module-grid">'])
    for m in data['modules']:
        info = m['metadata']
        search = json.dumps([m['name'], m['slug'], m['category'], info, m['attributes']], ensure_ascii=False)
        parts.append(f'<article class="module-card" data-type="{m["category"]}" data-search="{e(search)}">')
        parts.append('<div class="module-card-heading"><div class="module-logo">')
        parts.append(f'<span aria-hidden="true">{e(m["name"][:2].upper())}</span>')
        if m['logo']:
            parts.append(f'<img src="{e(m["logo"])}" alt="" loading="lazy" referrerpolicy="no-referrer">')
        parts.append(f'</div><div><span class="module-badge">{GROUPS[m["category"]]}</span><h2>{e(m["name"])}</h2><code>{e(m["slug"])}</code></div></div><p class="module-description">{e(m["description"])}</p>')
        if m['attributes'].get('topics'):
            labels = ''.join(f'<li>{e(t)}</li>' for t in m['attributes']['topics'])
            parts.append(f'<ul class="module-topics" aria-label="Topics">{labels}</ul>')
        parts.append('<details><summary>Module details</summary><dl>')
        for key in ('note', 'module-type', 'input', 'output', 'requirements', 'features', 'references', 'author', 'version'):
            value = info.get(key) or m['attributes'].get(key)
            if value:
                if isinstance(value, list):
                    value = '\n'.join(str(x) for x in value)
                parts.append(f'<dt>{e(key.replace("-", " ").title())}</dt><dd>{e(value)}</dd>')
        parts.append(f'</dl></details><a class="module-source" href="{e(m["source"])}">View source <span aria-hidden="true">↗</span><span class="module-sr-only"> for {e(m["name"])}</span></a></article>')
    parts.extend(['</div><p class="module-empty" hidden>No modules match your search. Try fewer terms or reset the filters.</p>',
                  f'<p class="module-provenance">Generated from <a href="{REPO}">misp-modules</a>' + (f' · revision <a href="{REPO}/commit/{data["revision"]}">{data["revision"][:12]}</a>' if data['revision'] else ' · local snapshot') + '.</p></section>'])
    return '\n'.join(parts) + '\n'


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists() or path.read_text() != text:
        path.write_text(text, encoding='utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', help='Offline checkout or .tar.gz archive')
    parser.add_argument('--ref', default='main', help='Upstream branch, tag or commit')
    parser.add_argument('--timeout', type=float, default=30)
    parser.add_argument('--website-root', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--output', type=Path, help='Standalone preview directory')
    args = parser.parse_args()
    try:
        if args.timeout <= 0:
            raise ValueError('Timeout must be positive')
        data = catalog(*load_source(args.source, args.ref, args.timeout))
        body = render(data)
        assets = Path(__file__).resolve().parents[1] / 'static'
        css = (assets / 'css/module-catalog.css').read_text()
        js = (assets / 'js/module-catalog.js').read_text()
        raw = json.dumps(data, ensure_ascii=False, indent=2) + '\n'
        if args.output:
            write(args.output / 'modules.html', '<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>MISP modules</title><style>body{font-family:system-ui;margin:0 auto;padding:32px;max-width:1200px;color:#183549}' + css + '</style><main><h1>MISP modules</h1><p>Explore integrations for enrichment, import, export, workflows and gathering.</p>' + body + '</main><script>' + js + '</script></html>')
            write(args.output / 'modules.json', raw)
        else:
            write(args.website_root / 'layouts/shortcodes/module-catalog.html', '<link rel="stylesheet" href="{{ "css/module-catalog.css" | relURL }}">\n' + body + '<script src="{{ "js/module-catalog.js" | relURL }}" defer></script>\n')
            write(args.website_root / 'static/data/modules.json', raw)
        print(f'Generated {data["count"]} modules ({data["revision"] or "local snapshot"})')
    except (ValueError, OSError, SyntaxError, KeyError, tarfile.TarError) as error:
        parser.exit(1, f'Error: {error}\n')


if __name__ == '__main__':
    main()
