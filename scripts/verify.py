"""Verify the generated INFRA Tech site before publishing to Pages."""

import argparse
import json
import os
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree as ET

BRANDS = {'INFRA Tech', 'INFRA Services', 'INFRA Security', 'INFRA LDAP'}
BRAND_PATTERN = re.compile(r'(?:TODAY )?INFRA (?:Tech|Services|Security|LDAP)(?![a-z])', re.I)


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = set()

    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            if name in ('href', 'src') and value:
                self.links.add(value)


def verify(site):
    site = site.resolve()
    docs = site / 'docs'
    entries = json.loads((docs / 'versions.json').read_text())['projects']
    if sorted(entry['project'] for entry in entries) != ['infra-ldap', 'infra-security', 'infra-services']:
        raise ValueError('Incomplete project index')
    center = (docs / 'index.html').read_text(encoding='utf-8')
    for entry in entries:
        reference = docs / entry['reference']
        api = docs / entry['api']
        for path in (reference / 'index.html', reference / '_/css/site.css', docs / entry['guide'],
                     api / 'index.html', api / 'element-list', api / 'allclasses-index.html'):
            if not path.is_file() or not path.stat().st_size:
                raise ValueError(f'Missing or empty file: {path}')
        if any(entry['version'] not in page for page in (center, (reference / 'index.html').read_text(),
                                                         (api / 'index.html').read_text())):
            raise ValueError(f"Wrong documentation version: {entry['project']}")
        for key in ('guide', 'reference', 'api'):
            if f'href="{entry[key]}"' not in center:
                raise ValueError(f'Missing documentation link: {entry[key]}')

    paths = {p for p in site.rglob('*') if p.is_file()}
    size = sum(p.stat().st_size for p in paths)
    if size > 1_000_000_000:
        raise ValueError('Site exceeds the GitHub Pages size limit')
    for sitemap in site.rglob('sitemap.xml'):
        base = 'https://infra-tech.cn/' + sitemap.relative_to(site).as_posix().removesuffix('sitemap.xml')
        locations = ET.parse(sitemap).findall('.//{*}loc')
        if not locations:
            raise ValueError(f'Empty sitemap: {sitemap}')
        for node in locations:
            if not node.text.startswith(base) or not (site / urlsplit(node.text).path[1:]).exists():
                raise ValueError(f'Invalid sitemap location: {node.text}')

    for page in paths:
        if page.suffix != '.html':
            continue
        content = page.read_text(encoding='utf-8')
        for name in BRAND_PATTERN.findall(content):
            if name not in BRANDS:
                raise ValueError(f'Unexpected brand spelling {name!r} in {page.relative_to(site)}')
        parser = Links()
        parser.feed(content)
        for link in parser.links:
            url = urlsplit(link)
            if url.scheme == 'file':
                raise ValueError(f'Local file URL in {page}: {link}')
            if url.scheme or url.netloc or not url.path:
                continue
            path = unquote(url.path)
            target = site / path[1:] if path.startswith('/') else page.parent / path
            target = Path(os.path.normpath(target))
            if target not in paths and target / 'index.html' not in paths:
                raise ValueError(f'Broken link in {page.relative_to(site)}: {link}')
    print(f'Checked {len(entries)} projects, {len(paths)} files, {size / 1_000_000:.1f} MB')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('site', type=Path)
    verify(parser.parse_args().site)
