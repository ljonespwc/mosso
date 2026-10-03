"""Extract the homepage's silent violin motif from the preserved Octet engraving.

Run from any directory: .venv/bin/python source/homepage-motion/prepare.py
Only writes the four homepage artwork files under app/images/home-notes/score/.
"""
from pathlib import Path
import copy
import json
import re
import xml.etree.ElementTree as E

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "source/mendelssohn-octet/finale/assets"
OUT = ROOT / "app/images/home-notes/score"
NS = "http://www.w3.org/2000/svg"
XLINK = "http://www.w3.org/1999/xlink"
N = {"s": NS}
E.register_namespace("", NS)
E.register_namespace("xlink", XLINK)
SCALE = .06
PART, FIRST, LAST = 1, 21, 32  # Violin II, source bars 21–32.


def values(text):
    return list(map(float, re.findall(r"-?\d+(?:\.\d+)?", text)))


def group(elements, transform=None):
    g = E.Element(f"{{{NS}}}g")
    if transform:
        g.set("transform", transform)
    for el in elements:
        g.append(copy.deepcopy(el))
    return g


def save(name, elements, width, height, color="#c0c6c2"):
    svg = E.Element(f"{{{NS}}}svg", {
        "viewBox": f"0 0 {width} {height}",
        "width": str(width * 2), "height": str(height * 2),
        "fill": color, "color": color,
    })
    used = {u.get(f"{{{XLINK}}}href")[1:]
            for el in elements for u in el.iter(f"{{{NS}}}use")}
    defs = E.SubElement(svg, f"{{{NS}}}defs")
    for definition in source_defs:
        if definition.get("id") in used:
            defs.append(copy.deepcopy(definition))
    style = E.SubElement(svg, f"{{{NS}}}style")
    style.text = "path,polygon{stroke:currentColor}"
    svg.extend(elements)
    (OUT / name).write_bytes(E.tostring(svg))


root = E.parse(SOURCE / "continuous.svg").getroot()
source_defs = root.find("s:defs", N)
measures = root.findall('.//s:g[@class="measure"]', N)
first_staff = measures[0].findall('s:g[@class="staff"]', N)[PART]
staff_ys = [values(p.get("d"))[1] for p in first_staff.findall("s:path", N)]
origin_y = staff_ys[2]
staffs = [m.findall('s:g[@class="staff"]', N)[PART]
          for m in measures[FIRST - 1:LAST]]
origin_x = values(staffs[0].find("s:path", N).get("d"))[0]
end_x = values(staffs[-1].find("s:path", N).get("d"))[2]
cycle = (end_x - origin_x) * SCALE
events = {e["id"]: e for e in json.loads((SOURCE / "timed-notes.json").read_text())
          if e["part"] == PART and FIRST <= e["measure"] <= LAST}

OUT.mkdir(parents=True, exist_ok=True)
height = 160
elements, atlas, notes = [], [], []
# Each isolated source note has its own cell, so its flash cannot colour a beam,
# rest, accidental, ledger line, or neighbouring note.
box = [-80, -1150, 650, 2300]
cell_w, cell_h = box[2] * SCALE, box[3] * SCALE
columns = 10
for staff in staffs:
    music = [el for el in staff if el.tag == f"{{{NS}}}g"
             and el.get("class") not in ("clef", "keySig", "meterSig")]
    elements.append(group(music, f"translate({-origin_x * SCALE} {height / 2 - origin_y * SCALE}) scale({SCALE})"))
    boundary = values(staff.find("s:path", N).get("d"))[2]
    bar = E.Element(f"{{{NS}}}path", {
        "d": f"M{(boundary - origin_x) * SCALE} {height / 2 + (staff_ys[0] - origin_y) * SCALE} v{(staff_ys[-1] - staff_ys[0]) * SCALE}",
        "stroke-width": ".8", "opacity": ".28",
    })
    elements.append(bar)
    for note in staff.findall('.//s:g[@class="note"]', N):
        use = note.find('s:g[@class="notehead"]/s:use', N)
        x, y = values(use.get("transform"))[:2]
        event = events[note.get("id")]
        index = len(notes)
        left, top = index % columns * cell_w, index // columns * cell_h
        shapes = [el for el in note if el.get("class") in ("notehead", "stem", "flag", "dots")]
        atlas.append(group(shapes, f"translate({left - (x + box[0]) * SCALE} {top - (y + box[1]) * SCALE}) scale({SCALE})"))
        notes.append({
            "id": event["id"], "measure": event["measure"],
            "beat": event["beat"], "duration": event["duration"],
            "pitch": event["pitch"], "attack": event["attack"],
            "x": round((x - origin_x) * SCALE, 3),
            "y": round((y - origin_y) * SCALE, 3),
            "sprite": [round(left * 2, 3), round(top * 2, 3), cell_w * 2, cell_h * 2],
        })

assert {n["id"] for n in notes} == set(events), "Source event and engraving mismatch"
assert len({n["id"] for n in notes}) == len(notes), "Duplicate engraved notes"
assert all(n["attack"] for n in notes), "This motif requires independent note attacks"
save("notation.svg", elements, cycle, height)
save("notes.svg", atlas, columns * cell_w, ((len(notes) + columns - 1) // columns) * cell_h, "white")
header = [el for el in first_staff if el.get("class") in ("clef", "keySig")]
save("clef.svg", [group(header, f"translate(0 {height / 2 - origin_y * SCALE}) scale({SCALE})")], 80, height)
(OUT / "manifest.json").write_text(json.dumps({
    "source": "Mendelssohn Octet finale, Violin II, bars 21–32",
    "cycle": round(cycle, 3), "height": height,
    "staffLines": [round((y - origin_y) * SCALE, 3) for y in staff_ys],
    "noteBox": [v * SCALE for v in box], "headCenter": 6.8,
    "notes": notes,
}, indent=2) + "\n")
print(f"Extracted {len(notes)} source notes, {cycle:.1f}px loop, into {OUT.relative_to(ROOT)}")
