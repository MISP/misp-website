import importlib.util
import io
import json
from pathlib import Path
import tarfile
import tempfile
import unittest
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts/update_objects.py'
spec = importlib.util.spec_from_file_location('update_objects', SCRIPT)
objects = importlib.util.module_from_spec(spec)
spec.loader.exec_module(objects)


class ObjectCatalogTests(unittest.TestCase):
    def setUp(self):
        self.obj = {
            'name': 'Test', 'version': 1, 'meta-category': 'misc', 'description': 'A template.',
            'uuid': '94705fc5-2018-4886-8518-63381226bec4',
            'attributes': {'caseNumber': {'description': 'A number.', 'misp-attribute': 'text',
                                          'ui-priority': 0, 'multiple': True, 'to_ids': False}},
            'requiredOneOf': ['caseNumber'],
        }
        self.rels = {
            'name': 'relationships', 'version': 1, 'description': 'Example relationships.',
            'uuid': 'b002c0d6-320f-450d-82c4-b3aa15bbbd6c',
            'values': [
                {'name': 'Parent', 'description': 'Parent.', 'format': ['XFN'], 'opposite': 'Child'},
                {'name': 'Child', 'description': 'Child.', 'format': ['XFN'], 'opposite': 'Parent'},
                {'name': 'friend', 'description': 'Friend.', 'format': ['misp']},
                {'name': 'friend ', 'description': 'Legacy spelling.', 'format': ['misp']},
            ],
        }
        self.files = {'objects/Test/definition.json': self.obj, objects.RELATIONSHIPS: self.rels}

    def archive(self, prefix=''):
        stream = io.BytesIO()
        with tarfile.open(fileobj=stream, mode='w:gz') as archive:
            for path, data in self.files.items():
                raw = json.dumps(data).encode()
                member = tarfile.TarInfo(prefix + path)
                member.size = len(raw)
                archive.addfile(member, io.BytesIO(raw))
        return stream.getvalue()

    def collect(self):
        return objects.catalog(objects.archive_files(io.BytesIO(self.archive())))

    def test_pinned_download_preserves_exact_definitions(self):
        sha = 'a' * 40
        with patch.object(objects, 'fetch', side_effect=[
                json.dumps({'sha': sha}), self.archive('misp-objects-' + sha + '/')]) as fetch:
            data = objects.load_source()
        self.assertEqual(fetch.call_args_list[0].args[0], 'https://api.github.com/repos/MISP/misp-objects/commits/main')
        self.assertEqual(fetch.call_args_list[1].args[0], 'https://codeload.github.com/MISP/misp-objects/tar.gz/' + sha)
        self.assertEqual(data['revision'], sha)
        self.assertEqual(data['objects'], {'test': self.obj})
        self.assertEqual(data['relationships'], self.rels)

    def test_offline_sources_match_and_failure_preserves_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for path, data in self.files.items():
                (root / path).parent.mkdir(parents=True)
                (root / path).write_text(json.dumps(data))
            archive = root / 'source.tar.gz'
            archive.write_bytes(self.archive())
            objects.update(root, source=archive)
            output = root / 'assets/data/objects.json'
            expected = output.read_bytes()
            objects.update(root, source=root)
            self.assertEqual(output.read_bytes(), expected)
            (root / objects.RELATIONSHIPS).write_text('{}')
            with self.assertRaises(ValueError):
                objects.update(root, source=root)
            self.assertEqual(output.read_bytes(), expected)

    def test_reject_invalid_attributes_and_requirements(self):
        for changes in [{'attributes': {}}, {'required': ['missing']}, {'requiredOneOf': 'caseNumber'},
                        {'version': False}, {'name': '../escape'}]:
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                self.files['objects/Test/definition.json'] = {**self.obj, **changes}
                self.collect()

    def test_duplicate_path_unsafe_root_and_missing_definitions(self):
        self.files['objects/test/definition.json'] = {
            **self.obj, 'name': 'test', 'uuid': 'f8a7994b-1988-4700-acb3-dc55ed081e36'}
        with self.assertRaisesRegex(ValueError, 'duplicate template'):
            self.collect()
        with self.assertRaisesRegex(ValueError, 'Invalid archive'):
            objects.catalog(objects.archive_files(io.BytesIO(self.archive('../'))))
        self.files = {objects.RELATIONSHIPS: self.rels}
        with self.assertRaisesRegex(ValueError, 'Expected both'):
            self.collect()

    def test_opposites_and_formats(self):
        for changes in [{'name': 'friend'}, {'opposite': 'missing'}, {'opposite': 'friend'},
                        {'format': []}, {'format': 'XFN'}]:
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                values = self.rels['values']
                objects.validate_relationships({'values': [{**values[0], **changes}, *values[1:]]})
