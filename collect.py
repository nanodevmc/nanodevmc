"""Refresh the public profile snapshot. No credentials needed locally."""
import json
import os
import re
from collections import Counter
from pathlib import Path
from urllib.request import Request, urlopen

USER = 'nanodevmc'
ROOT = f'https://api.github.com/repos/{USER}'


def get(url):
    headers = {}
    if os.getenv('GITHUB_TOKEN'):
        headers['Authorization'] = 'Bearer ' + os.environ['GITHUB_TOKEN']
    with urlopen(Request(url, headers=headers), timeout=30) as response:
        return json.load(response)


def pages(url):
    for page in range(1, 100):
        batch = get(f'{url}?per_page=100&page={page}')
        yield from batch
        if len(batch) < 100:
            return


def project(name):
    url = f'{ROOT}/{name}'
    releases = [r for r in pages(url + '/releases') if not r['draft'] and not r['prerelease']]
    latest = next(iter(releases), None)
    runs = get(url + '/actions/runs?branch=main&per_page=25')['workflow_runs']
    run = next((r for r in runs if re.search('build|ci\\b|release|compile', r['name'], re.I)), None)
    commit = get(url + '/commits/main')
    return dict(tag=latest['tag_name'] if latest else None,
                downloads=sum(a['download_count'] for r in releases for a in r['assets']
                              if name == 'oxDesktop' and re.fullmatch(
                                  r'oxDesktop-(?:setup-(?:linux-)?x64[.][0-9.]+(?:[.]exe)?|'
                                  r'portable-x64[.][0-9.]+[.]zip|linux-x64[.][0-9.]+[.](?:AppImage|tar[.]gz))',
                                  a['name'])),
                build=(run['conclusion'] or run['status']) if run else None,
                run=run['html_url'] if run else None,
                date=commit['commit']['committer']['date'][:10], sha=commit['sha'])


def collect():
    repos = list(pages(f'https://api.github.com/users/{USER}/repos'))
    languages = Counter()
    for r in repos:
        if not r['fork']:
            languages.update(get(f"{ROOT}/{r['name']}/languages"))
    with urlopen(f'https://github.com/users/{USER}/contributions', timeout=30) as res:
        calendar = res.read().decode()
    days = sorted(re.findall(r'data-date="([\d-]+)"[^>]*data-level="(\d)"', calendar))
    if len(days) < 365:
        raise ValueError('Incomplete contribution calendar')
    total = re.search(r'([\d,]+)\s+contributions?\s+in the last year', calendar)
    return dict(stars={r['name']: r['stargazers_count'] for r in repos},
                languages=languages.most_common(), days=days, total=int(total[1].replace(',', '')),
                projects={name: project(name) for name in ('oxDesktop', 'Caolis')})


if __name__ == '__main__':
    Path('snapshot.json').write_text(json.dumps(collect(), indent=2) + '\n')
