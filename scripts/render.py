#!/usr/bin/env python3
"""Draws assets/history-dark.svg and history-light.svg from the story below and data/*.json."""
import html
import json
import pathlib
import random

ROOT = pathlib.Path(__file__).resolve().parent.parent
MAIN, CODE, YOGA, GUEST = range(4)
SHOWN_GUESTS = 5
WIDTH, TOP, STEP, TEXT = 640, 62, 38, 122
X = [30, 54, 78, 102]

# Newest first: (year, lane, message, badge).
STORY = [
    ('2026', MAIN, 'feat: Git Atlas, a commit graph of my own', ''),
    ('2024', MAIN, "merge 'code': full-stack developer, Stockholm", ''),
    ('2023', CODE, 'feat: React, then PHP and Symfony certificates', ''),
    ('2022', CODE, 'refactor!: quit the day job, all in', ''),
    ('2021', CODE, 'init: first lines of code, after hours', 'code'),
    ('2018', MAIN, 'chore: run sales for a veterinary lab in France', ''),
    ('2016', YOGA, 'feat: move to the USA and teach yoga', ''),
    ('2012', YOGA, 'init: unroll a mat, never roll it back', 'yoga'),
    ('2002', MAIN, 'initial commit: freight and logistics, France', ''),
]

DARK = {'bg': '#0d1117', 'ink': '#e6edf3', 'mute': '#8b949e', 'line': '#30363d',
        'lanes': ['#4cc9f0', '#ff9e64', '#9ece6a', '#bb9af7']}
LIGHT = {'bg': '#ffffff', 'ink': '#1f2328', 'mute': '#656d76', 'line': '#d1d9e0',
         'lanes': ['#0969da', '#bc4c00', '#1a7f37', '#8250df']}

STYLE = ('<style>text{font:14px ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}'
         '.p{stroke-dasharray:1;animation:d 1.6s ease-out both}.r{animation:f .5s ease-out both}'
         '.h{animation:h 2.4s ease-in-out infinite}.s{animation:h 4s ease-in-out infinite}'
         '@keyframes d{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}@keyframes f{from{opacity:0}to{opacity:1}}'
         '@keyframes h{50%{opacity:.25}}@media (prefers-reduced-motion:reduce){.p,.r,.h,.s{animation:none}}</style>')


def load(name, fallback):
    try:
        return json.loads((ROOT / 'data' / name).read_text()) or fallback
    except (OSError, ValueError):
        return fallback


def rows():
    top = [('next', MAIN, 'wip: whatever 2030 brings', 'HEAD')]
    release = load('release.json', None)
    if release:
        top.append((release['year'], MAIN, f"release: {release['repo']} {release['tag']}"[:48], ''))
    guests = load('guests.json', [])[-SHOWN_GUESTS:][::-1]
    if guests:
        top += [('@' + g['user'][:14], GUEST, g['message'], 'guests' if i == len(guests) - 1 else '')
                for i, g in enumerate(guests)]
    else:
        top.append(('you?', GUEST, 'open an issue to commit here', 'guests'))
    return top + STORY


def draw(colors, night):
    graph = rows()
    height = TOP + STEP * len(graph) + 14

    def y(i):
        return TOP + i * STEP

    main, code, yoga, guest = colors['lanes']
    index = {row[0]: i for i, row in enumerate(graph) if row[1] != GUEST}
    guest_rows = [i for i, row in enumerate(graph) if row[1] == GUEST]
    fork = next(i for i, row in enumerate(graph) if row[2].startswith('feat: Git Atlas'))
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" viewBox="0 0 {WIDTH} {height}" '
           'role="img" aria-label="A life drawn as a git log: logistics, yoga, sales, then code">', STYLE,
           f'<rect x=".5" y=".5" width="{WIDTH - 1}" height="{height - 1}" rx="10" fill="{colors["bg"]}" stroke="{colors["line"]}"/>']
    if night:
        sky = random.Random(2030)  # the same sky on every build
        for n in range(70):
            out.append(f'<circle class="{"s" if n % 9 == 0 else ""}" cx="{sky.uniform(8, WIDTH - 8):.0f}" '
                       f'cy="{sky.uniform(8, height - 8):.0f}" r="{sky.choice([.6, .8, 1.2])}" fill="#e6edf3" '
                       f'opacity="{sky.uniform(.15, .45):.2f}"/>')
        out.append('<path d="M604 17a12 12 0 1 0 11 17 10 10 0 0 1-11-17z" fill="#f2e9c9"/>')
        out.append('<defs><radialGradient id="g"><stop offset="0" stop-color="#4cc9f0" stop-opacity=".7"/>'
                   '<stop offset="1" stop-color="#4cc9f0" stop-opacity="0"/></radialGradient></defs>'
                   f'<circle class="h" cx="{X[MAIN]}" cy="{y(0)}" r="24" fill="url(#g)"/>')
    else:
        out.append('<circle cx="604" cy="27" r="9" fill="#f2b705"/>')
    out.append(f'<text x="20" y="30" fill="{colors["mute"]}">$ git log --graph --all '
               f'<tspan fill="{colors["ink"]}">sebastien</tspan></text>')

    def path(d, color):
        out.append(f'<path class="p" pathLength="1" d="{d}" fill="none" stroke="{color}" stroke-width="2.5" '
                   'stroke-linecap="round"/>')

    bottom = len(graph) - 1
    path(f'M{X[0]} {y(bottom)} L{X[0]} {y(0)}', main)
    sales, started, certified, merged = index['2018'], index['2021'], index['2023'], index['2024']
    path(f'M{X[0]} {y(sales)} C{X[0]} {y(sales) - 22} {X[1]} {y(started) + 18} {X[1]} {y(started)} '
         f'L{X[1]} {y(certified)} C{X[1]} {y(certified) - 22} {X[0]} {y(merged) + 20} {X[0]} {y(merged)}', code)
    path(f'M{X[0]} {y(bottom)} C{X[0]} {y(bottom) - 22} {X[2]} {y(bottom - 1) + 20} {X[2]} {y(bottom - 1)} '
         f'L{X[2]} {y(0)}', yoga)
    first, last = guest_rows[-1], guest_rows[0]
    path(f'M{X[0]} {y(fork)} C{X[0]} {y(fork) - 22} {X[3]} {y(first) + 22} {X[3]} {y(first)} L{X[3]} {y(last)}', guest)

    for i, (year, lane, message, badge) in enumerate(graph):
        color = colors['lanes'][lane]
        hollow = i == 0 or message.startswith('merge') or year == 'you?'
        out.append(f'<g class="r" style="animation-delay:{(bottom - i) * .12:.2f}s">')
        if i == 0:
            out.append(f'<circle class="h" cx="{X[0]}" cy="{y(0)}" r="10" fill="none" stroke="{main}" stroke-width="1.5"/>')
        out.append(f'<circle cx="{X[lane]}" cy="{y(i)}" r="5.5" fill="{colors["bg"] if hollow else color}" '
                   f'stroke="{color}" stroke-width="2.5"/>')
        x = TEXT
        if badge:
            width = len(badge) * 8.4 + 14
            out.append(f'<rect x="{x}" y="{y(i) - 11}" width="{width:.0f}" height="22" rx="6" fill="none" stroke="{color}"/>'
                       f'<text x="{x + 7}" y="{y(i) + 5}" fill="{color}">{badge}</text>')
            x += width + 9
        out.append(f'<text x="{x:.0f}" y="{y(i) + 5}" fill="{colors["ink"]}">{html.escape(message)}</text>'
                   f'<text x="{WIDTH - 20}" y="{y(i) + 5}" text-anchor="end" fill="{colors["mute"]}">'
                   f'{html.escape(year)}</text></g>')
    out.append(f'<text class="r" x="{X[2] + 10}" y="{y(0) - 16}" fill="{yoga}" style="animation-delay:1.6s;font-size:11px">'
               'yoga: still running, never merged</text></svg>')
    return ''.join(out) + '\n'


if __name__ == '__main__':
    (ROOT / 'assets/history-dark.svg').write_text(draw(DARK, True))
    (ROOT / 'assets/history-light.svg').write_text(draw(LIGHT, False))
