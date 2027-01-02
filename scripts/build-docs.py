"""Build the INFRA Tech Pages site from the three project checkouts."""

import argparse
import json
import os
import re
import shutil
import subprocess
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from xml.etree import ElementTree as ET

from verify import verify

ROOT = Path(__file__).resolve().parents[1]
BASE = 'https://infra-tech.cn/docs/'
# Repository, display name, default branch, Gradle documentation module, first chapter.
PROJECTS = (
    ('infra-services', 'INFRA Services', 'master', 'infra-service-docs', 'getting-started.html'),
    ('infra-security', 'INFRA Security', 'main', 'infra-security-docs', 'web/getting-started.html'),
    ('infra-ldap', 'INFRA LDAP', 'main', '', 'getting-infra-ldap.html'),
)


def redirect(path, target):
    path.write_text(f'''<!doctype html>
<html lang="zh-CN"><meta charset="utf-8"><title>参考手册 — INFRA Tech</title>
<meta http-equiv="refresh" content="0; url={target}">
<p><a href="{target}">打开参考手册</a></p>
<script>location.replace(document.querySelector('a').href + location.search + location.hash)</script>
</html>
''', encoding='utf-8')


def build_project(args, docs, project, name, branch, module, guide):
    repo = args.sources / project
    source = repo / module
    properties = (repo / 'gradle.properties').read_text(encoding='utf-8')
    match = re.search(r'^version\s*=\s*(\d+(?:\.\d+)+(?:-[\w.-]+)?-SNAPSHOT)\s*$', properties, re.M)
    if not match:
        raise ValueError(f'Expected a SNAPSHOT version in {repo}/gradle.properties')
    version = match[1]
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True, cwd=repo).strip()
    snapshot = docs / project / 'snapshot'
    reference = snapshot / 'reference'
    url = BASE + project + '/snapshot/reference'
    print(f'Building {project} {version} ({commit[:12]})', flush=True)
    # The aggregate Javadoc task reads classpaths across modules; run it serially.
    gradle = ['./gradlew', '--no-daemon', '--no-parallel', '--max-workers=4', '--no-configuration-cache',
              '--init-script', ROOT / 'scripts/docs-api.gradle']
    npm = ['npm', 'install', '--no-save', '--no-package-lock', '--ignore-scripts', '--no-audit', '--no-fund']
    if args.offline:
        gradle.append('--offline')
        npm.append('--offline')
    prefix = f':{module}:' if module else ':'
    env = dict(os.environ, DOCS_PROJECT=project, DOCS_NAME=name, DOCS_MODULE=module)
    subprocess.run([*gradle, prefix + 'generateAntoraResources', prefix + 'api'], cwd=repo, env=env, check=True)
    subprocess.run(npm, cwd=source, check=True)
    antora = ['node_modules/.bin/antora', 'generate', '--stacktrace', '--redirect-facility', 'static',
              '--url', url, '--to-dir', reference, '--extension', ROOT / 'scripts/antora-site.cjs']
    if args.ui_bundle:
        antora.extend(['--ui-bundle-url', args.ui_bundle.resolve()])
    env.update(CI='true', DOCS_BRANCH=branch, DOCS_GUIDE=guide)
    subprocess.run([*antora, 'antora-playbook.yml'], cwd=source, env=env, check=True)
    # Pages only serves these files at the site root.
    (reference / '404.html').unlink(missing_ok=True)
    (reference / 'robots.txt').unlink(missing_ok=True)

    # Security and LDAP ship Javadoc as an Antora attachment. Serve it once, at
    # the same sibling path as Services and today-infra.cn, including deep links.
    if project == 'infra-services':
        shutil.copytree(source / 'build/api', snapshot / 'api')
    else:
        (reference / 'api/java').rename(snapshot / 'api')
    for page in reference.rglob('*.html'):
        content = page.read_text(encoding='utf-8')
        content = re.sub(r'href="((?:\.\./)*)api/java/', r'href="\1../api/', content)
        content = content.replace(f'href="{BASE}"', 'href="/docs/"')
        page.write_text(content, encoding='utf-8')
    redirect(snapshot / 'index.html', 'reference/')
    redirect(snapshot.parent / 'index.html', 'snapshot/reference/')
    return {'project': project, 'branch': branch, 'commit': commit, 'version': version,
            'guide': f'{project}/snapshot/reference/{guide}', 'reference': f'{project}/snapshot/reference/',
            'api': f'{project}/snapshot/api/'}


def assemble(args, site):
    for name in ('index.html', 'robots.txt', 'sitemap.xml', 'CNAME', '.nojekyll'):
        shutil.copyfile(ROOT / name, site / name)
    for name in ('assets', 'projects', 'tools'):
        shutil.copytree(ROOT / name, site / name)
    docs = site / 'docs'
    docs.mkdir()
    entries = [build_project(args, docs, *project) for project in PROJECTS]
    # Javadoc requests the default site icon, unlike the website's explicit SVG.
    shutil.copyfile(docs / entries[0]['reference'] / '_/img/favicon.ico', site / 'favicon.ico')
    built = datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')
    template = (ROOT / 'docs/index.html').read_text(encoding='utf-8')
    sitemap = ET.Element('sitemapindex', xmlns='http://www.sitemaps.org/schemas/sitemap/0.9')
    for entry in entries:
        template = template.replace(f"<!-- {entry['project']} -->", entry['version'])
        ET.SubElement(ET.SubElement(sitemap, 'sitemap'), 'loc').text = BASE + entry['reference'] + 'sitemap.xml'
    (docs / 'index.html').write_text(template.replace('<!-- build-time -->', f'构建于 {built}'), encoding='utf-8')
    (docs / 'versions.json').write_text(json.dumps({'built': built, 'projects': entries}, indent=2) + '\n')
    ET.ElementTree(sitemap).write(docs / 'sitemap.xml', encoding='utf-8', xml_declaration=True)
    verify(site)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sources', type=Path, default=ROOT.parent, help='parent directory of the project checkouts')
    parser.add_argument('--site', type=Path, default=ROOT / 'build/site', help='new output directory')
    parser.add_argument('--offline', action='store_true', help='use cached Gradle and npm dependencies')
    parser.add_argument('--ui-bundle', type=Path, help='local Antora UI bundle ZIP')
    args = parser.parse_args()
    args.sources = args.sources.resolve()
    if args.site.exists() or args.site.is_symlink():
        parser.error(f'Output already exists: {args.site}. Choose a new --site directory.')
    args.site.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.site.parent) as tmp:
        output = Path(tmp).resolve() / 'site'
        output.mkdir()
        assemble(args, output)
        output.rename(args.site)
    print(f'Built {args.site}')
