#!/usr/bin/env python3
"""Writes the newest release of the owner's public repositories to data/release.json."""
import json
import os
import pathlib
import urllib.request

OWNER = os.environ.get('GITHUB_REPOSITORY_OWNER', 'Anoerak')
DATA = pathlib.Path(__file__).resolve().parent.parent / 'data/release.json'


def get(path):
    headers = {'Accept': 'application/vnd.github+json', 'User-Agent': 'profile-graph'}
    if os.environ.get('GITHUB_TOKEN'):
        headers['Authorization'] = 'Bearer ' + os.environ['GITHUB_TOKEN']
    request = urllib.request.Request('https://api.github.com' + path, headers=headers)
    with urllib.request.urlopen(request, timeout=30) as reply:
        return json.load(reply)


def main():
    found = []
    for repo in get(f'/users/{OWNER}/repos?per_page=100&sort=pushed'):
        if repo['fork'] or repo['archived'] or repo['private']:
            continue
        for release in get(f"/repos/{OWNER}/{repo['name']}/releases?per_page=10"):
            if not release['draft'] and not release['prerelease']:
                found.append((release['published_at'], repo['name'], release['tag_name']))
    value = None
    if found:
        date, name, tag = max(found)
        value = {'year': date[:4], 'repo': name, 'tag': tag}
    DATA.write_text(json.dumps(value) + '\n')


if __name__ == '__main__':
    main()
