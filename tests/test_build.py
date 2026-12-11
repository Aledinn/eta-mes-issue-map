import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

spec = importlib.util.spec_from_file_location('build', Path(__file__).parents[1] / 'scripts/build.py')
build = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build)

class MapTests(unittest.TestCase):
    def issue(self, number, state='OPEN', owners=None, deps=None, body=''):
        return {'number': number, 'title': f'Issue {number}', 'state': state,
                'assignees': [{'login': name} for name in (owners or [])],
                'blockedBy': {'nodes': [{'number': d} for d in (deps or [])]}, 'body': body}

    def test_colours_and_closed_prerequisites(self):
        data = build.from_github([self.issue(1, 'CLOSED', ['user']), self.issue(2, deps=[1]),
                                 self.issue(3, owners=['user'], deps=[2]), self.issue(4, deps=[3])])
        with tempfile.TemporaryDirectory() as folder:
            build.render(data, Path(folder))
        self.assertEqual([n['category'] for n in data['nodes']], ['closed', 'ready', 'active', 'open'])

    def test_private_body_not_published_and_union_of_explicit_links(self):
        data = build.from_github([self.issue(1), self.issue(2), self.issue(3, deps=[1],
            body='Private text.\n## Depends on\n#2\n## Example\n#999')])
        self.assertEqual(data['nodes'][-1]['deps'], [1, 2])
        self.assertNotIn('Private text', json.dumps(data))

    def test_cycle_and_empty_response_fail(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(ValueError):
                build.render(build.from_github([self.issue(1, deps=[2]), self.issue(2, deps=[1])]), Path(folder))
            with self.assertRaises(ValueError):
                build.render(build.from_github([]), Path(folder))

    def test_title_cannot_end_script_element(self):
        data = build.from_github([self.issue(1)])
        data['nodes'][0]['title'] = '</script><img src=x onerror=alert(1)>'
        with tempfile.TemporaryDirectory() as folder:
            build.render(data, Path(folder))
            output = (Path(folder) / 'index.html').read_text(encoding='utf-8')
        self.assertNotIn('</script><img', output)

if __name__ == '__main__':
    unittest.main()
