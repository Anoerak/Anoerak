#!/usr/bin/env python3
"""Adds the approved issue to data/guests.json. The title and the name are a stranger's text: data only, never run."""
import json
import os
import pathlib
import re
import unicodedata

DATA = pathlib.Path(__file__).resolve().parent.parent / 'data/guests.json'
MAX_MESSAGE = 34


def clean(title):
    title = re.sub(r'^\s*commit\s*:\s*', '', title, flags=re.I)
    title = ''.join(' ' if c.isspace() else c for c in title
                    if c.isspace() or not unicodedata.category(c).startswith('C'))
    return ' '.join(title.split())[:MAX_MESSAGE].strip()


def main():
    issue = json.loads(pathlib.Path(os.environ['GITHUB_EVENT_PATH']).read_text())['issue']
    user, message = issue['user']['login'], clean(issue['title'])
    if not re.fullmatch(r'[A-Za-z0-9-]{1,39}', user) or not message:
        raise SystemExit('Nothing to add: the title is empty or the author is not a person.')
    guests = [g for g in json.loads(DATA.read_text()) if g['user'] != user]  # one commit per person
    guests.append({'user': user, 'message': message})
    DATA.write_text(json.dumps(guests, indent=2, ensure_ascii=False) + '\n')


if __name__ == '__main__':
    main()
