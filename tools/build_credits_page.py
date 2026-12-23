"""Turn the game's plain-text art credits into a readable web page.

Usage: python3 tools/build_credits_page.py "public/play/LPC credits.txt" public/credits/index.html
Every entry in the text file appears on the page; the text file stays the source of truth.
"""

import re
import sys
from collections import Counter
from html import escape
from pathlib import Path

SHEETS = {  # friendly names for the tile sheets
    "lpc_terrain.png": "Terrain and plants",
    "lpc_walls.png": "Walls",
    "lpc_walls2.png": "Walls",
    "lpc_floors.png": "Floors and rugs",
    "lpc_building.png": "Buildings",
    "lpc_street.png": "Streets",
    "lpc_furniture.png": "Furniture",
    "lpc_items.png": "Objects",
}
LICENCES = [
    (r"CC0", "CC0", "https://creativecommons.org/publicdomain/zero/1.0/"),
    (r"OGA-BY", "OGA-BY 3.0", "https://static.opengameart.org/OGA-BY-3.0.txt"),
    (r"CC-BY(?!-SA)", "CC-BY 3.0", "https://creativecommons.org/licenses/by/3.0/"),
    (r"CC-BY-SA", "CC-BY-SA 3.0", "https://creativecommons.org/licenses/by-sa/3.0/"),
    (r"GPL 2", "GPL 2.0", "https://www.gnu.org/licenses/old-licenses/gpl-2.0.html"),
    (r"GPL 3", "GPL 3.0", "https://www.gnu.org/licenses/gpl-3.0.html"),
]
PEOPLE = {  # one person, several spellings
    "elizawy": "Eliza Wyatt (DeathsDarling)",
    "eliza wyatt": "Eliza Wyatt (DeathsDarling)",
    "lanea zimmerman": "Lanea Zimmerman (Sharm)",
    "bluecarrot16": "BlueCarrot16",
    "bencreating": "Benjamin K. Smith (BenCreating)",
    "johannes sjölund": "Johannes Sjölund (wulax)",
    "stephen challener": "Stephen Challener (Redshrike)",
}


def people(text):
    """Split "A, B (b), C" into names, folding each person's aliases together."""
    for name in re.split(r",\s*(?![^()]*\))", text):
        name = name.strip().rstrip(".")
        if name:
            yield PEOPLE.get(re.sub(r"\s*\(.*", "", name).lower(), name)


def links(text):
    return [u.rstrip(".,)") for u in re.findall(r"https?://\S+", text)]


def parse(text):
    """Yield (section, title, artists, licence, sources, note) for every credited piece."""
    section, lines = "", text.split("\n")
    custom, start = False, next((i for i, l in enumerate(lines) if set(l.strip()) == {"-"} and len(l.strip()) > 5), len(lines))
    for line in lines[: start - 1]:
        if line.startswith("## "):
            custom = "Party Street" in line
        elif line.startswith("| ") and not line.startswith("| asset"):
            title, sheet, who, licence, source = [c.strip() for c in line.strip().strip("|").split("|")]
            yield SHEETS.get(sheet, sheet), title, who, licence, links(source), ""
        elif m := re.match(r"- \*\*`?(.+?)`?\*\*(.*)", line):
            title, rest = m[1], m[2]
            if not custom:
                m = re.match(r": (.*?) \(((?:[^()]*(?:CC|GPL|OGA)[^()]*))\)(.*)", rest)
                yield "Character parts", title, m[1], m[2], links(m[3]), ""
            elif "Authors:" in rest:
                who, licence = rest.split("Authors:")[1].split("| Licences:")
                yield "Composed characters", re.sub(r"^lpc_|\.png$", "", title).title(), who.strip(), licence, [], ""
            else:
                note = re.sub(r"^ \(cols.*?\): ", "", rest).replace("`", "")
                yield "Adapted for Party Street", title, "", note, [], note
        elif custom and line.startswith("- "):
            yield "Adapted for Party Street", "Animal sprites", "", line, [], line[2:]
    # The LPC Revised files: a folder name, then entries underlined with dashes.
    folder = "LPC Revised"
    i = start - 4  # the first folder name sits just above the first entry
    while i < len(lines):
        if i + 1 < len(lines) and re.fullmatch(r"\s*-{6,}\s*", lines[i + 1]):
            title, fields, i = lines[i].strip(), [], i + 2
            while i < len(lines) and (m := re.match(r"\s+([A-Z()]+):\s*(.*)", lines[i])):
                fields.append((m[1], m[2]))
                i += 1
            get = lambda *keys: " ".join(v for k, v in fields if k in keys)
            yield "LPC Revised: " + folder, title, get("ARTIST(S)"), get("LICENSE"), links(get("SOURCE")), get("DETAILS", "NOTE", "NOTES")
            continue
        if re.fullmatch(r"(FX|Objects|Structure|Terrain|_ Palette)(/.*)?", lines[i].strip()):
            path = lines[i].strip().lstrip("_ ").split("/")
            folder = {"FX": "Effects"}.get(path[0], ", ".join(path[1:] or path))
        i += 1


def badges(text):
    return "".join(f'<a class="lic" href="{url}">{name}</a>' for pattern, name, url in LICENCES if re.search(pattern, text))


def host(url):
    site = re.sub(r"^https?://(www\.)?", "", url).split("/")[0]
    return {"opengameart.org": "OpenGameArt", "github.com": "GitHub"}.get(site, site)


def row(title, who, licence, sources, note):
    title = title.replace("_", " ")
    title = title[0].upper() + title[1:]
    if who.startswith("see LPC Revised"):
        who = 'LPC Revised artists, <a href="#lpc-revised">listed below</a>'
    else:
        who = escape(", ".join(dict.fromkeys(people(who))))
    src = "".join(f' <a href="{escape(u)}">{host(u)}</a>' for u in dict.fromkeys(sources))
    note = f'<p class="about">{escape(note)}</p>' if note else ""
    by = f"<p>{who}</p>" if who else ""
    return f'<li><div><h4>{escape(title)}</h4>{by}{note}</div><p class="meta">{badges(licence)}{src}</p></li>'


def main(source, target):
    text = Path(source).read_text()
    entries, groups, count = list(parse(text)), {}, Counter()
    for section, *entry in entries:
        groups.setdefault(section, []).append(entry)
        if not entry[1].startswith("see "):
            count.update(set(people(entry[1])))
    count.update({n: 0 for n in people("Craftpix.net 2D Game Assets")})  # named in the LPC Revised readme
    names = "".join(f"<li>{escape(n)}</li>" for n, _ in sorted(count.items(), key=lambda c: (-c[1], c[0].lower())))
    body, seen = "", False
    order = sorted(groups, key=lambda g: g.startswith("LPC Revised"))
    for name in order:
        if name.startswith("LPC Revised") and not seen:
            seen = True
            body += ('</div><h2 id="lpc-revised">LPC Revised, piece by piece</h2><p class="lede">The full credits that come with '
                     "Eliza Wyatt's collection, including pieces the game doesn't use.</p><div class=\"groups\">")
        rows = groups[name]
        body += (f'<details><summary>{escape(name.removeprefix("LPC Revised: "))} <span>{len(rows)}</span></summary>'
                 f'<ul class="pieces">{"".join(row(*r) for r in rows)}</ul></details>')
    page = Path("site/credits.template.html").read_text()
    Path(target).parent.mkdir(parents=True, exist_ok=True)
    Path(target).write_text(page.replace("{{ARTISTS}}", names).replace("{{GROUPS}}", f'<div class="groups">{body}</div>'))
    print(target, len(entries), "credits,", len(count), "artists,", len(groups), "groups")


if __name__ == "__main__":
    main(*sys.argv[1:])
