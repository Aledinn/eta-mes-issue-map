"""Build the public issue map from a GitHub response or a sanitized snapshot."""
import argparse
import json
import re
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def from_github(raw):
    """Keep only titles, states, assignees and explicit dependency links."""
    items = {issue['number']: issue for issue in raw}
    nodes, edges = [], []
    for issue in raw:
        section = re.search(r'## Depends on\s*(.*?)(?=\n## |\Z)', issue.get('body') or '', re.S)
        described = set(map(int, re.findall(r'#(\d+)', section.group(1)))) if section else set()
        native = {item['number'] for item in issue['blockedBy']['nodes']}
        deps = sorted((described | native) & items.keys())
        nodes.append({'id': issue['number'], 'title': issue['title'], 'state': issue['state'],
                      'owners': [a['login'] for a in issue['assignees']], 'deps': deps})
        edges.extend({'from': dep, 'to': issue['number'],
                      'source': 'GitHub' if dep in native else 'Issue description'} for dep in deps)
    return {'nodes': nodes, 'edges': edges, 'updated': datetime.now(timezone.utc).isoformat(timespec='seconds')}

def render(snapshot, output):
    nodes = snapshot['nodes']
    if not nodes:
        raise ValueError('Refusing to replace the map with an empty issue response')
    lookup, levels, visiting = {n['id']: n for n in nodes}, {}, set()
    def level(issue):
        if issue in levels:
            return levels[issue]
        if issue in visiting:
            raise ValueError(f'Dependency cycle at issue {issue}')
        visiting.add(issue)
        levels[issue] = max((level(d) + 1 for d in lookup[issue]['deps']), default=0)
        visiting.remove(issue)
        return levels[issue]
    columns = {}
    for node in sorted(nodes, key=lambda n: n['id']):
        node['level'] = level(node['id'])
        open_deps = [d for d in node['deps'] if lookup[d]['state'] == 'OPEN']
        node['category'] = ('closed' if node['state'] == 'CLOSED' else 'active' if node['owners']
                            else 'open' if open_deps else 'ready')
        group = columns.setdefault(node['level'], [])
        node['x'], node['y'] = 40 + node['level'] * 290, 65 + len(group) * 155
        group.append(node)
    template = (ROOT / 'scripts/template.html').read_text(encoding='utf-8')
    payload = json.dumps(snapshot, ensure_ascii=False).replace('<', '\\u003c')
    output.mkdir(parents=True, exist_ok=True)
    (output / 'index.html').write_text(template.replace('__DATA__', payload), encoding='utf-8')
    (output / '.nojekyll').touch()

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--input', type=Path, help='Temporary gh issue list JSON response')
    parser.add_argument('--output', type=Path, default=ROOT / 'public')
    args = parser.parse_args()
    snapshot = from_github(json.loads(args.input.read_text(encoding='utf-8-sig'))) if args.input else json.loads((ROOT / 'data/snapshot.json').read_text(encoding='utf-8'))
    render(snapshot, args.output)
