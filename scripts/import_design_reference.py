"""Extract approved text and asset geometry from high fidelity Figma references.

Development-only input. Temporary Figma URLs and raw JSX never ship in the site.
"""
import json
import re
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Node:
    def __init__(self, tag, attrs=None):
        self.tag, self.attrs, self.children = tag, dict(attrs or []), []

    def text(self):
        parts = []
        for child in self.children:
            if isinstance(child, str):
                # Figma emits template literals for spaces and inline paragraphs.
                child = re.sub(r'\{`(.*?)`\}', r'\1', child, flags=re.S)
                parts.append(child)
            else:
                parts.append(child.text())
                if child.tag == 'p':
                    parts.append('\n')
        value = ''.join(parts)
        return '\n'.join(re.sub(r'\s+', ' ', p).strip() for p in value.split('\n') if p.strip())

    def walk(self):
        yield self
        for child in self.children:
            if isinstance(child, Node):
                yield from child.walk()


class Parser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node('root')
        self.stack = [self.root]

    def handle_starttag(self, tag, attrs):
        node = Node(tag, attrs)
        self.stack[-1].children.append(node)
        if tag not in ('img', 'br', 'input', 'hr', 'meta', 'link'):
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        self.stack[-1].children.append(Node(tag, attrs))

    def handle_endtag(self, tag):
        if len(self.stack) > 1:
            self.stack.pop()

    def handle_data(self, data):
        self.stack[-1].children.append(data)


def main():
    pages = {}
    for path in (ROOT / 'design-reference').glob('*.jsx'):
        code = path.read_text()
        parser = Parser()
        parser.feed(code[code.index('return (') + 8:code.rindex(');')])
        asset_map = dict(re.findall(r'const (\w+) = `\$\{assetPathPrefix\}/([^`]+)`;', code))
        nodes = {}
        for node in parser.root.walk():
            node_id = node.attrs.get('data-node-id')
            if node_id:
                images = []
                for image in node.walk():
                    if image.tag == 'img':
                        variable = image.attrs.get('src', '').strip('{}')
                        images.append({'file': asset_map.get(variable), 'class': image.attrs.get('classname', '')})
                nodes[node_id] = {'name': node.attrs.get('data-name', ''), 'tag': node.tag,
                                  'text': node.text(), 'class': node.attrs.get('classname', ''),
                                  'children': [x.attrs.get('data-node-id') for x in node.children if isinstance(x, Node)],
                                  'images': images}
        pages[path.stem.replace('-', ':')] = nodes
    target = ROOT / 'src' / 'figma-content.json'
    target.write_text(json.dumps(pages, ensure_ascii=False, indent=2) + '\n')
    print(f'{len(pages)} approved views imported to {target}')


if __name__ == '__main__':
    main()
