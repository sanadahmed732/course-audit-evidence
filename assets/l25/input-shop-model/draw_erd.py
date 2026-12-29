# Reads the ERD in erd.md, and draws it in erd.html. Nothing leaves this machine.
#   python draw_erd.py
# erd.md is written in Mermaid, so GitHub draws the same file too. This program knows the small part that the lecture uses.
import re
import sys
from pathlib import Path

LINK = re.compile(r"(\w+)\s+(\|\||\|o|\}o|\}\|)(?:--|\.\.)(\|\||o\||o\{|\|\{)\s+(\w+)\s*:\s*(.+)")
FACT = re.compile(r'(\w+)\s+(\w+)\s*((?:(?:PK|FK|UK)(?:\s*,\s*)?)*)\s*(?:"[^"]*")?')
INK, RUST, PAPER, LINE = "#15171C", "#B93D0E", "#F5F2EA", "#D5CFC0"
ROW, HEAD, GAP, SPACE = 30, 44, 270, 46


def stop(number, text):
    print(f"STOPPED: line {number} of erd.md: {text}")
    sys.exit(1)


def read():
    tables, links, inside, name = {}, [], False, None
    for number, line in enumerate(Path("erd.md").read_text(encoding="utf-8").splitlines(), 1):
        line = line.strip()
        if line.startswith("```"):
            inside = line == "```mermaid"
        elif not inside or not line or line == "erDiagram" or line.startswith("%%"):
            continue
        elif name:
            fact = FACT.fullmatch(line)
            if line == "}":
                name = None
            elif fact:
                tables[name].append((fact[2], fact[1], re.findall("PK|FK|UK", fact[3])))
            else:
                stop(number, "expected a type, a name, and then PK or FK")
        elif re.fullmatch(r"\w+\s*\{", line):
            name = line.rstrip("{ ")
            tables.setdefault(name, [])
        elif LINK.fullmatch(line):
            one, left, right, other, label = LINK.fullmatch(line).groups()
            links.append((one, left, right, other, label.strip('" ')))
        else:
            stop(number, "this is not a table and not a link")
    if name:
        stop(number, f"the table {name} has no closing brace")
    for one, _, _, other, _ in links:
        tables.setdefault(one, [])
        tables.setdefault(other, [])
    return tables, links


def many(sign):
    return "{" in sign or "}" in sign


def columns(tables, roads):
    """The parents stand on the left, and the children on the right."""
    level = dict.fromkeys(tables, 0)
    for _ in tables:
        for parent, child, *_ in roads:
            level[child] = min(max(level[child], level[parent] + 1), len(tables))
    last = max(level.values(), default=0)
    parents = {road[0] for road in roads}
    level = {name: level[name] if name in parents else last for name in tables} if roads else level
    for _ in tables:
        for name in parents:
            level[name] = max(0, min(level[road[1]] for road in roads if road[0] == name) - 1)
    used = sorted(set(level.values()))
    places = [[name for name in tables if level[name] == one] for one in used]
    for _ in range(6):
        for column in places:
            spot = {name: at / max(1, len(col) - 1) if len(col) > 1 else 0.5 for col in places for at, name in enumerate(col)}
            near = {name: [spot[b if a == name else a] for a, b, *_ in roads if name in (a, b)] for name in column}
            column.sort(key=lambda name: sum(near[name]) / len(near[name]) if near[name] else 0.5)
    return places


def foot(x, y, side, sign):
    """The sign at the end of a line. side is 1 when the table is on the left of the line, and -1 when it is on the right."""
    draw = f'<path d="M{x + side * 26} {y - 9}V{y + 9}"/>' if "o" not in sign else f'<circle cx="{x + side * 29}" cy="{y}" r="7" fill="{PAPER}"/>'
    if many(sign):
        return draw + f'<path d="M{x + side * 20} {y}L{x} {y - 10}M{x + side * 20} {y}L{x} {y + 10}"/>'
    return draw + f'<path d="M{x + side * 14} {y - 9}V{y + 9}"/>'


def draw(tables, links):
    roads = [(b, a, right, left, label) if many(left) and not many(right) else (a, b, left, right, label) for a, left, right, b, label in links]
    size = {name: (max([len(name) * 13 + 40] + [len(f"{fact} {kind}") * 10.5 + 110 for fact, kind, _ in facts]), HEAD + ROW * max(1, len(facts)) + 10) for name, facts in tables.items()}
    places, spot, x = columns(tables, roads), {}, 50
    high = max(sum(size[name][1] + SPACE for name in column) - SPACE for column in places)
    for column in places:
        wide = max(size[name][0] for name in column)
        free = (high - sum(size[name][1] for name in column)) / (len(column) + 1)
        y = 50 + free
        for name in column:
            spot[name] = (x, y, wide, size[name][1])
            y += size[name][1] + free
        x += wide + GAP
    out = [f'<g fill="none" stroke="{INK}" stroke-width="2.4">']
    words = []
    leave, come = ({name: sorted((road for road in roads if road[end] == name), key=lambda road: spot[road[1 - end]][1]) for name in tables} for end in (0, 1))
    ends = {}
    for road in roads:
        (_, ay, _, ah), (_, by, _, bh) = spot[road[0]], spot[road[1]]
        ends[road] = (ay + ah * (leave[road[0]].index(road) + 1) / (len(leave[road[0]]) + 1), by + bh * (come[road[1]].index(road) + 1) / (len(come[road[1]]) + 1))
    # A line that goes down turns later than the ones under it, and a line that goes up turns before them. So they do not cross.
    order = sorted(roads, key=lambda road: (ends[road][0] > ends[road][1], ends[road][0] * (1 if ends[road][0] <= ends[road][1] else -1)))
    for road in order:
        parent, child, first, second, label = road
        (ax, _, aw, _), bx, (y1, y2) = spot[parent], spot[child][0], ends[road]
        turn = bx - 50 - 20 * [one for one in order if spot[one[1]][0] == bx].index(road)
        out.append(f'<path d="M{ax + aw} {y1:.0f}H{turn}V{y2:.0f}H{bx}"/>' + foot(ax + aw, round(y1), 1, first) + foot(bx, round(y2), -1, second))
        words.append(f'<text x="{ax + aw + 44}" y="{y1 - 9:.0f}" font-size="17" fill="#4A4D55" stroke="{PAPER}" stroke-width="6" paint-order="stroke">{label}</text>')
    out.append("</g>")
    for name, (x0, y0, wide, tall) in spot.items():
        out.append(f'<rect x="{x0}" y="{y0:.0f}" width="{wide}" height="{tall}" fill="white" stroke="{INK}" stroke-width="2"/>'
                   f'<rect x="{x0}" y="{y0:.0f}" width="{wide}" height="{HEAD - 6}" fill="{INK}"/>'
                   f'<text x="{x0 + 14}" y="{y0 + 27:.0f}" font-size="21" font-weight="bold" fill="{PAPER}">{name}</text>')
        for number, (fact, kind, keys) in enumerate(tables[name]):
            y = y0 + HEAD + ROW * number + 20
            out.append(f'<text x="{x0 + 14}" y="{y:.0f}" font-size="16" font-weight="bold" fill="{RUST}">{" ".join(keys)}</text>'
                       f'<text x="{x0 + 76}" y="{y:.0f}" font-size="18" fill="{INK}">{fact} <tspan fill="#6B6E76" font-size="15">{kind}</tspan></text>')
    return x - GAP + 50, high + 100, "\n".join(out + words)


tables, links = read()
if not tables:
    stop(1, "there is no table in it")
wide, tall, picture = draw(tables, links)
Path("erd.html").write_text(f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>ERD</title>
<style>body {{ margin: 0; background: {PAPER}; }} svg {{ display: block; width: 100vw; height: 100vh; font-family: Consolas, monospace; }}</style></head>
<body><svg viewBox="0 0 {wide:.0f} {tall:.0f}">
{picture}
</svg></body></html>
""", encoding="utf-8")
print(f"{len(tables)} tables and {len(links)} links are in erd.html")
