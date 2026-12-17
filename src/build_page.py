"""Build the Hyperspawn repository map from the live org state (src/org_state.json, written by collect_org.py) and the
org registry (../_org_kit/ecosystem.json, or src/ecosystem.json when the kit is not beside this repository).
Curated content (what feeds what, the walk-throughs, the card lines) is in this file.

Writes:
    index.html            the interactive map (the GitHub Pages site)
    _render/fragment.html the same page without the document wrapper (for previews)
    _render/poster.html   the static map, for the README picture  -> render_readme.py makes readme/map.png
    _render/cards.html    one card per repository                 -> render_readme.py makes readme/cards/*.png
    readme/snippet.md     the README block (map picture, four paths, repository cards, Hugging Face line)
"""
from __future__ import annotations

import datetime as dt
import html
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
RENDER = ROOT / "_render"
RENDER.mkdir(exist_ok=True)
(ROOT / "readme").mkdir(exist_ok=True)
STATE = json.loads((HERE / "org_state.json").read_text(encoding="utf-8"))
_eco = ROOT.parent / "_org_kit" / "ecosystem.json"
ECO = json.loads((_eco if _eco.is_file() else HERE / "ecosystem.json").read_text(encoding="utf-8"))
IMG = {p.stem: f"img/{p.name}" for p in (ROOT / "img").iterdir()}
IMG.setdefault("Dropbear", "img/hero.jpg")
IMG.setdefault("dropbear_media", "img/v1_1.jpg")
if (ROOT / "readme" / "map.png").is_file():
    IMG.setdefault("hyperspawn.github.io", "readme/map.png")
E = html.escape
SITE = "https://hyperspawn.github.io/"
RAW = "https://raw.githubusercontent.com/Hyperspawn/hyperspawn.github.io/main/"
GH = "https://github.com/Hyperspawn/"
SINCE = "2026-11-28"

DOMAINS = {
    "front": ("Dropbear", "Start here: the robot, its versions, the build guide, this map and the org profile.", "--d-front"),
    "hardware": ("Hardware", "CAD, printed parts, BOM, electronics and firmware.", "--d-hardware"),
    "actuators": ("Actuators", "The motors: drivers, which motor goes where, the test bench.", "--d-actuators"),
    "sim": ("Simulation", "Robot models for MuJoCo, URDF tools, RViz, Gazebo, ROS 2 and Isaac.", "--d-sim"),
    "learning": ("Learning and control", "Training, motions, policies, benchmarks, teleop and the twin.", "--d-learning"),
    "media": ("Media and lab", "3D model, renders, press kit and lab equipment.", "--d-media"),
    "spare": ("Empty placeholders", "Created in 2025 and not filled yet.", "--d-spare"),
}
DOMAIN_HEX = {"front": "#e9ecf1", "hardware": "#d95926", "actuators": "#d55181", "sim": "#199e70",
              "learning": "#3987e5", "media": "#c98500", "hf": "#a3abb9", "spare": "#707989"}
EXTRA = {
    "urdf2mjcf": ("sim", "A fork of a URDF-to-MJCF converter, used for the early MuJoCo models."),
    "dropbear_brain": ("spare", "Empty since May 2025: a README only."),
    "opencycloid-hs": ("spare", "Empty since May 2025: a README only."),
    "openqdd-hs": ("spare", "Empty since May 2025: a README only."),
}
# Layout: four columns; the front banner across the top; Hugging Face along the bottom.
COLS = [
    [("actuators", ["myactuator-can", "dropbear_actuators", "actuator-testbench"]),
     ("media", ["dropbear_media", "dropbear_blender", "dropbear_crane"]),
     ("spare", ["dropbear_brain", "opencycloid-hs", "openqdd-hs"])],
    [("hardware", ["dropbear_hardware", "dropbear_cad", "dropbear_printables", "dropbear_bom", "dropbear_electronics",
                   "dropbear_firmware", "dropbear_carapace", "Dropbear-Neck-Assembly", "dropbear-feet"])],
    [("sim", ["dropbear_sim", "dropbear_mjcf", "dropbear_urdf", "dropbear_rviz", "dropbear_gazebo", "dropbear_ros",
              "hyperspawn_isaacstack", "dropbear_isaac", "dropbear_rl", "urdf2mjcf"])],
    [("learning", ["dropbear-wbc", "dropbear_motions", "dropbear_testing", "dropbear_sim2real", "llm-control",
                   "dropbear_teleop", "dropbear-locomotion", "dropbear-research", "dropbear_control"])],
]
BANNER = ["hyperspawn.github.io", "dropbear_docs", "Dropbear", ".github"]  # one per column
HF_ORDER = ["Hyperspawn/dropbear-cad", "Hyperspawn/dropbear-cad-data", "Hyperspawn/dropbear-carapace-data",
            "Hyperspawn/dropbear-3d", "Hyperspawn/dropbear-motions", "Hyperspawn/dropbear-wbc"]
HF_INFO = {
    "Hyperspawn/dropbear-cad": ("dropbear_hardware", "The v2 assembly as one GLB, the v1 USD and FBX, and the newer Isaac USD used by dropbear_rl."),
    "Hyperspawn/dropbear-cad-data": ("dropbear_cad", "The CAD pipeline's inputs and outputs: frames, meshes, fitted brackets, reports."),
    "Hyperspawn/dropbear-carapace-data": ("dropbear_carapace", "Print files for Mk.16, the Mk.9 scenes and the teaser."),
    "Hyperspawn/dropbear-3d": ("dropbear_blender", "The rigged model with hands, every earlier rig, the unrigged model, scenes and the teaser project."),
    "Hyperspawn/dropbear-motions": ("dropbear_motions", "138 motion clips on Dropbear's own body, with a catalogue."),
    "Hyperspawn/dropbear-wbc": ("dropbear-wbc", "Trained policies (September and October), robot assets, motions and videos."),
}
# kind: feeds (what one repo produces and another uses), hub (index links, shown on focus only), hf (heavy files)
EDGES = [
    ("dropbear_actuators", "dropbear_cad", "feeds", "the motor for each joint"),
    ("dropbear_actuators", "dropbear_bom", "feeds", "the motors to buy"),
    ("dropbear_cad", "dropbear_hardware", "feeds", "the v2 assembly"),
    ("dropbear_cad", "dropbear_printables", "feeds", "the parts v2 changed"),
    ("dropbear_cad", "dropbear_docs", "feeds", "the build guide, generated"),
    ("dropbear_hardware", "dropbear_carapace", "feeds", "the frame the panels sit on"),
    ("dropbear_hardware", "dropbear_mjcf", "feeds", "the robot model, per version"),
    ("dropbear_hardware", "dropbear_urdf", "feeds", "the robot model, per version"),
    ("dropbear_electronics", "dropbear_firmware", "feeds", "the CAN buses and motor IDs"),
    ("myactuator-can", "dropbear_firmware", "feeds", "the motor protocol"),
    ("actuator-testbench", "dropbear_sim2real", "feeds", "measured motor models"),
    ("dropbear_urdf", "dropbear_rviz", "feeds", "the URDF"),
    ("dropbear_urdf", "dropbear_gazebo", "feeds", "the URDF"),
    ("dropbear_urdf", "dropbear_ros", "feeds", "the URDF"),
    ("dropbear_motions", "dropbear-wbc", "feeds", "reference motions"),
    ("dropbear-wbc", "dropbear_testing", "feeds", "the engine the benchmarks run on"),
    ("dropbear-wbc", "llm-control", "feeds", "the tracking policy"),
    ("dropbear-wbc", "dropbear_sim2real", "feeds", "the twin it documents"),
    ("dropbear_carapace", "dropbear_blender", "feeds", "scenes to render"),
    ("dropbear_carapace", "dropbear_media", "feeds", "renders"),
    ("dropbear_blender", "dropbear_media", "feeds", "renders and clips"),
] + [("Dropbear", h, "hub", "clones it with dropbear.repos") for h in
     ("dropbear_hardware", "myactuator-can", "dropbear_sim", "dropbear-wbc", "dropbear_media")] + [
    ("dropbear_sim", s, "hub", "submodule") for s in
    ("dropbear_mjcf", "dropbear_urdf", "dropbear_rviz", "dropbear_gazebo", "dropbear_isaac", "dropbear_rl")] + [
    ("dropbear_hardware", "Hyperspawn/dropbear-cad", "hf", "fetch_data.py"),
    ("dropbear_rl", "Hyperspawn/dropbear-cad", "hf", "the newer Isaac USD"),
    ("dropbear_cad", "Hyperspawn/dropbear-cad-data", "hf", "fetch_data.py"),
    ("dropbear_carapace", "Hyperspawn/dropbear-carapace-data", "hf", "fetch_data.py"),
    ("dropbear_blender", "Hyperspawn/dropbear-3d", "hf", "fetch_data.py"),
    ("dropbear_motions", "Hyperspawn/dropbear-motions", "hf", "fetch_data.py"),
    ("dropbear-wbc", "Hyperspawn/dropbear-wbc", "hf", "the assets manifest"),
]
TOURS = [
    {"id": "build", "name": "Build it", "line": "From choosing motors to a step-by-step build guide.", "steps": [
        ("dropbear_actuators", "Start with the motors. Dropbear v2 has 22: 10 X8-120, 4 X10-200, 4 X6-60, and the 4 X8 Pros it already had. This repository says which motor goes in which joint, from datasheets and the torque each joint needed in recorded motions."),
        ("dropbear_cad", "The new motors are fitted into the CAD: brackets re-made around each one, strength checked with FEA (the ankle cranks must be aluminium), range of motion checked. Out comes the v2 assembly, 649 parts in one GLB."),
        ("dropbear_hardware", "The master CAD. v2 sits in front; v1, the 2025 Fusion design it grew from, sits behind it. Heavy files come from Hugging Face with one command."),
        ("dropbear_printables", "What to make: v2 changed 56 printed parts, moved 8 to machined 7075 aluminium and re-machines 16 existing aluminium parts."),
        ("dropbear_bom", "What it costs, per version. The v2 list comes to $12,006 at public prices, most of it the 18 new motors."),
        ("dropbear_electronics", "Power and wiring for v2: a 48 V bus, a 13S battery, four CAN buses at 1 Mbit/s and every motor's ID. No schematic or PCB exists yet; the requirements are written down."),
        ("dropbear_docs", "The build guide, generated from the v2 CAD: 90 steps, each part shown where it goes in the assembly."),
    ]},
    {"id": "sim", "name": "Simulate and train it", "line": "From the CAD to a walking policy, and what a sim result proves.", "steps": [
        ("dropbear_hardware", "Every simulation starts from the CAD."),
        ("dropbear_mjcf", "MuJoCo models of v1, v1.1 and v2. The robot's 27 closed loops are collapsed into 22 joints so any simulator can load it; each version carries its own motors."),
        ("dropbear_urdf", "The same three models as URDF, for the tools that take URDF: RViz, Gazebo and ROS 2."),
        ("dropbear_sim", "The simulation hub: every simulation repository as a submodule, and a table to pick your simulator."),
        ("dropbear_motions", "138 clips, 14 minutes of motion on Dropbear's own body: walking, turning, squats, lunges, kicks, jumps, dances and push recoveries."),
        ("dropbear-wbc", "Whole-body control. The full closed-loop robot in Isaac Lab with datasheet motors, trained to walk and to track motions. The policies are on Hugging Face."),
        ("dropbear_testing", "Every policy is benchmarked: shoves from 8 directions, 6 terrains, motor heat and torque limits, and whether the robot really did the motion. The default walker survives 0.8 m/s from its weakest side, in simulation."),
        ("dropbear_sim2real", "What a simulation result does and does not prove: how the twin is built and every known place it differs from the real robot."),
    ]},
    {"id": "motors", "name": "The motors", "line": "From the box to a measured motor model.", "steps": [
        ("myactuator-can", "Drivers, diagnostics and the setup guide for the MyActuator motors, including the CEM series protocol and manuals."),
        ("actuator-testbench", "Every motor goes over the bench before it goes into the robot: incoming checks, twin measurements, CAN health and a dyno plan."),
        ("dropbear_firmware", "One ESP32 node per limb runs real-time motor control over CAN."),
        ("dropbear_sim2real", "Bench measurements replace the datasheet motor model in the digital twin."),
    ]},
    {"id": "look", "name": "See it and film it", "line": "Body panels, the 3D model, the press kit and the lab.", "steps": [
        ("dropbear_carapace", "Body panels generated on the frame: 38 printable shells in four design languages (GHOST, FORGE, EXO, APEX). The git history is the 16 versions, Mk.1 to Mk.16."),
        ("dropbear_blender", "The rigged 3D model with hands, every earlier rig and the scenes, 10 GB on Hugging Face, plus scripts that check whether an animation is physically possible for the real robot."),
        ("dropbear_media", "The press kit: logos, renders, a lab photo, a video index and the brand notes."),
        ("llm-control", "Type a sentence and the robot moves: language picks a motion and a policy trained on the motor twin performs it. In simulation."),
        ("dropbear_crane", "Next for the real robot: a 200 kg rolling gantry that hangs Dropbear at chest height while it learns to stand. Designed and checked, not built."),
    ]},
]
VERSIONS = [
    {"id": "v1", "name": "v1", "what": "The 2025 CAD", "status": "Design", "img": "img/v1.jpg",
     "img_alt": "Dropbear v1, the 2025 CAD render",
     "rows": [("Legs", "X10-S2 1:35 at hip roll, hip pitch and knee"), ("Ankles", "X8 Pro"),
              ("Joints", "22 + 6 neck steppers"), ("Mass", "56.2 kg (CAD)"), ("Height", "1.86 m")]},
    {"id": "v1.1", "name": "v1.1", "what": "The robot as built", "status": "On the bench", "img": "img/v1_1.jpg",
     "img_alt": "The real Dropbear in the lab",
     "rows": [("Legs", "hip roll not installed; CEM-60 at hip pitch and knee"), ("Hip yaw", "X10 1:7"),
              ("Joints", "20 powered + 6 neck"), ("Mass", "not weighed (about 60-65 kg)"), ("Height", "1.86 m")]},
    {"id": "v2", "name": "v2", "what": "The final actuators", "status": "CAD and simulation done; parts to order",
     "img": "img/v2.jpg", "img_alt": "Which motor is where in Dropbear v2",
     "rows": [("Legs", "X8-120 hip roll and pitch, X10-200 knee, X8-120 hip yaw"), ("Ankles", "X6-60, two per foot"),
              ("Joints", "22 + 6 neck steppers"), ("Mass", "59.6 kg (simulation)"), ("To buy", "10 X8-120, 4 X10-200, 4 X6-60, about $12,000")]},
]
# README cards: the groups, in order, and a short line for each card (the registry lines are too long for a card).
CARD_GROUPS = [
    ("front", "Start here", ["Dropbear", "dropbear_docs", "hyperspawn.github.io"]),
    ("hardware", None, ["dropbear_hardware", "dropbear_cad", "dropbear_printables", "dropbear_bom", "dropbear_electronics",
                        "dropbear_firmware", "dropbear_carapace", "Dropbear-Neck-Assembly", "dropbear-feet"]),
    ("actuators", None, ["myactuator-can", "dropbear_actuators", "actuator-testbench"]),
    ("sim", None, ["dropbear_sim", "dropbear_mjcf", "dropbear_urdf", "dropbear_rviz", "dropbear_gazebo", "dropbear_ros",
                   "hyperspawn_isaacstack", "dropbear_isaac", "dropbear_rl"]),
    ("learning", None, ["dropbear-wbc", "dropbear_motions", "dropbear_testing", "dropbear_sim2real", "llm-control",
                        "dropbear_teleop", "dropbear-locomotion", "dropbear-research", "dropbear_control"]),
    ("media", None, ["dropbear_media", "dropbear_blender", "dropbear_crane"]),
]
CARD_LINE = {
    "Dropbear": "The robot: its versions, the roadmap and where to start.",
    "dropbear_docs": "The build guide: 90 steps, generated from the CAD.",
    "hyperspawn.github.io": "This map, interactive, with four walk-throughs.",
    "dropbear_hardware": "The master CAD: v2 in front, v1 behind it.",
    "dropbear_cad": "Fit any motor, re-make its brackets, check them.",
    "dropbear_printables": "Every printed part: STLs, print plates and settings.",
    "dropbear_bom": "What to buy for each version, with public prices.",
    "dropbear_electronics": "48 V power, the battery, CAN buses and motor IDs.",
    "dropbear_firmware": "The ESP32 CAN bridge and motor utilities.",
    "dropbear_carapace": "Body panels: four design languages, Mk.1 to Mk.16.",
    "Dropbear-Neck-Assembly": "The six-axis Stewart-platform neck and head.",
    "dropbear-feet": "The feet, with pressure sensing.",
    "myactuator-can": "Driver and diagnostics for the MyActuator motors.",
    "dropbear_actuators": "Which motor goes in which joint, and why.",
    "actuator-testbench": "Bench tests: endurance, load and torque curves.",
    "dropbear_sim": "Every simulation in one place: pick your simulator.",
    "dropbear_mjcf": "MuJoCo models of v1, v1.1 and v2, with scenes.",
    "dropbear_urdf": "URDF models of every hardware version.",
    "dropbear_rviz": "The robot in RViz, with joint sliders.",
    "dropbear_gazebo": "Dropbear in Gazebo with ros2_control.",
    "dropbear_ros": "ROS 2: hardware interface, control and safety.",
    "hyperspawn_isaacstack": "The 2025 Isaac Sim stack.",
    "dropbear_isaac": "v1 training in Isaac Sim and Isaac Lab (2025).",
    "dropbear_rl": "v1 reinforcement-learning experiments (2025).",
    "dropbear-wbc": "Whole-body control: training and trained policies.",
    "dropbear_motions": "138 motion clips on Dropbear's own body.",
    "dropbear_testing": "Benchmarks: pushes, terrain, loads, motion fidelity.",
    "dropbear_sim2real": "The digital twin and every sim-to-real finding.",
    "llm-control": "Type a sentence and the robot moves. In simulation.",
    "dropbear_teleop": "Full-body teleoperation from a Meta Quest.",
    "dropbear-locomotion": "The first walker (v0.1, v0.2). Walking is in dropbear-wbc now.",
    "dropbear-research": "Locomotion research: checkpoints and rewards.",
    "dropbear_control": "Control stack: motor library, GR00T and Isaac bridges.",
    "dropbear_media": "The press kit: renders, logos and films.",
    "dropbear_blender": "The rigged 3D model, scenes and render scripts.",
    "dropbear_crane": "A 200 kg gantry that holds the robot while it learns.",
}
CARD_AREA = {"front": "Start here", "hardware": "Hardware", "actuators": "Actuators", "sim": "Simulation",
             "learning": "Learning", "media": "Media and lab"}
MONO = {"dropbear_bom": "BOM", "dropbear_electronics": "48 V", "dropbear_firmware": "ESP32", "dropbear-feet": "FEET",
        "actuator-testbench": "BENCH", "dropbear_sim": "SIM", "dropbear_urdf": "URDF", "dropbear_gazebo": "GZ",
        "dropbear_ros": "ROS 2", "dropbear_sim2real": "TWIN", ".github": "ORG"}

# ---------------------------------------------------------------- repository records
reg = {r["name"]: r for r in ECO["repos"]}
live = {r["name"]: r for r in STATE["live"]}
repos = {}
for col in COLS:
    for dom, names in col:
        for n in names:
            repos[n] = dom
for n in BANNER:
    repos[n] = "front"
missing = [n for n in repos if n not in live]
assert not missing, f"not public or not collected: {missing}"


def status(n: str, st: dict, lv: dict) -> str:
    cm = st["commits"]
    if lv["createdAt"][:10] >= "2026-11-30" and not lv["isFork"]:
        return "new"
    if lv["createdAt"][:10] >= "2026-11-30" and lv["isFork"]:
        return "forked"
    if not cm:
        return "empty" if st["n_files"] <= 2 else "unchanged"
    if all(c["msg"].startswith("Licences:") for c in cm):
        return "licence"
    return "work"


R = {}
for n, dom in repos.items():
    st, lv = STATE["repos"][n], live[n]
    R[n] = {
        "name": n, "domain": dom,
        "line": reg[n]["line"] if n in reg else EXTRA[n][1],
        "status": status(n, st, lv), "fork": lv["isFork"], "url": lv["url"],
        "created": lv["createdAt"][:10], "files": st["n_files"], "commits": st["commits"],
        "tags": st["tags"], "releases": st["releases"], "old_licences": st["old_licences"],
        "img": IMG.get(n), "stars": lv["stargazerCount"],
        "lang": (lv.get("primaryLanguage") or {}).get("name"),
    }
HF = {}
for k in HF_ORDER:
    v = STATE["hf"][k]
    HF[k] = {"name": k, "short": k.split("/")[1], "kind": v["kind"], "files": v["files"], "bytes": v["bytes"],
             "top": [t for t in v["top"] if not t.startswith(".") and t not in ("README.md", "LICENSE")],
             "repo": HF_INFO[k][0], "line": HF_INFO[k][1],
             "url": ("https://huggingface.co/datasets/" if v["kind"] == "dataset" else "https://huggingface.co/") + k}


def gb(b: int) -> str:
    return f"{b / 1e9:.1f} GB" if b >= 1e9 else f"{b / 1e6:.0f} MB"


# ---------------------------------------------------------------- map geometry
CW, GAP, PH, STEP, HEAD, X0 = 250, 34, 34, 42, 40, 16
BAN_Y, BAN_TOP, BAN_H = 50, 14, 80          # banner nodes, banner district
Y0 = BAN_TOP + BAN_H + 24                   # first district below the banner
COLX = [X0 + i * (CW + GAP) for i in range(4)]
W = COLX[3] + CW + 58


def layout(cols):
    pos, districts = {}, []
    for ci, col in enumerate(cols):
        y = Y0
        for dom, names in col:
            h = HEAD + len(names) * STEP + 4
            districts.append((dom, COLX[ci] - 8, y, CW + 16, h, len(names)))
            for i, n in enumerate(names):
                pos[n] = (COLX[ci], y + HEAD + i * STEP, CW, PH, ci)
            y += h + 22
    for i, n in enumerate(BANNER):
        pos[n] = (COLX[i], BAN_Y, CW, PH, i)
    bottom_cols = max(pos[n][1] + PH for n in pos if pos[n][4] > 0 and pos[n][1] > BAN_Y)
    shelf_y = bottom_cols + 56
    hfw = (COLX[3] + CW - COLX[1] - 5 * 12) / 6
    for i, k in enumerate(HF_ORDER):
        pos[k] = (COLX[1] + i * (hfw + 12), shelf_y + 50, hfw, 84, -1)
    h = max(shelf_y + 50 + 84 + 16, max(d[2] + d[4] for d in districts) + 16)
    return pos, districts, shelf_y, h


def make_edge_path(pos, shelf_y):
    def anchor(n, side):
        x, y, w, h, _ = pos[n]
        return {"l": (x, y + h / 2), "r": (x + w, y + h / 2), "t": (x + w / 2, y), "b": (x + w / 2, y + h)}[side]

    def edge_path(a, b, kind="feeds"):
        xa, ya, wa, ha, ca = pos[a]
        xb, yb, wb, hb, cb = pos[b]
        if kind == "hf":  # orthogonal: out the right side, down the gap, along under the columns, into the disk
            x1, y1 = xa + wa, ya + ha / 2
            gx = x1 + GAP / 2 if ca < 3 else x1 + 22
            tx, ty = xb + wb / 2, yb
            by = shelf_y + 38
            r = 8
            sgn = 1 if tx > gx else -1
            return (f"M{x1:.1f},{y1:.1f} H{gx - r:.1f} Q{gx:.1f},{y1:.1f} {gx:.1f},{y1 + r:.1f} V{by - r:.1f} "
                    f"Q{gx:.1f},{by:.1f} {gx + sgn * r:.1f},{by:.1f} H{tx - sgn * r:.1f} Q{tx:.1f},{by:.1f} {tx:.1f},{by + r:.1f} V{ty:.1f}")
        if ya <= BAN_Y or yb <= BAN_Y:  # to or from the banner
            top, low = (a, b) if ya < yb else (b, a)
            xt, yt = anchor(top, "b")
            same = pos[low][4] == pos[top][4]
            xl, yl = anchor(low, "t") if same else anchor(low, "l" if pos[low][0] > xt else "r")
            if same:  # up the gap to the right of the column, so it never runs behind another node
                x, y, w, hh, _ = pos[top]
                xr, yr = anchor(low, "r")
                gx, sx, ty, r = x + w + 11, x + w - 26, y + hh + 14, 7
                return (f"M{sx:.1f},{y + hh:.1f} V{ty - r:.1f} Q{sx:.1f},{ty:.1f} {sx + r:.1f},{ty:.1f} H{gx - r:.1f} "
                        f"Q{gx:.1f},{ty:.1f} {gx:.1f},{ty + r:.1f} V{yr - r:.1f} Q{gx:.1f},{yr:.1f} {gx - r:.1f},{yr:.1f} H{xr:.1f}")
            return f"M{xt:.1f},{yt:.1f} C{xt:.1f},{yt + 60:.1f} {xl + (-50 if xl < xt else 50):.1f},{yl:.1f} {xl:.1f},{yl:.1f}"
        if ca == cb:  # same column: loop out on the right
            x1, y1 = anchor(a, "r")
            x2, y2 = anchor(b, "r")
            dx = min(14 + 5 * abs(y2 - y1) / STEP, 30)
            return f"M{x1:.1f},{y1:.1f} C{x1 + dx:.1f},{y1:.1f} {x2 + dx:.1f},{y2:.1f} {x2:.1f},{y2:.1f}"
        if ca < cb:
            x1, y1 = anchor(a, "r")
            x2, y2 = anchor(b, "l")
        else:
            x1, y1 = anchor(a, "l")
            x2, y2 = anchor(b, "r")
        dx = max(26, abs(x2 - x1) / 2)
        s = 1 if x2 > x1 else -1
        return f"M{x1:.1f},{y1:.1f} C{x1 + s * dx:.1f},{y1:.1f} {x2 - s * dx:.1f},{y2:.1f} {x2:.1f},{y2:.1f}"

    return edge_path


def tw(s, px=13.5):
    return len(s) * px * 0.56


def map_svg(poster: bool):
    """The map as SVG. poster=True: the static README picture (no empty placeholders, no release status)."""
    cols = [[(d, ns) for d, ns in col if not (poster and d == "spare")] for col in COLS]
    pos, districts, shelf_y, h = layout(cols)
    edge_path = make_edge_path(pos, shelf_y)
    shown = {n for n in pos}
    svg = [f'<svg class="map" viewBox="0 0 {W:.0f} {h:.0f}" role="group" aria-label="Map of the Hyperspawn repositories">']
    svg.append('<g class="districts">')
    svg.append(f'<rect class="district" x="{X0 - 8}" y="{BAN_TOP}" width="{COLX[3] + CW + 8 - X0 + 8}" height="{BAN_H}" rx="12" style="--dc:var(--d-front)"/>')
    svg.append(f'<text class="dlabel" x="{X0 + 6}" y="{BAN_TOP + 24}" style="fill:var(--d-front)">DROPBEAR · START HERE</text>')
    for dom, x, y, w, hh, k in districts:
        name, _, var = DOMAINS[dom]
        dash = ' stroke-dasharray="4 4"' if dom == "spare" else ""
        svg.append(f'<rect class="district" x="{x}" y="{y}" width="{w}" height="{hh}" rx="12" style="--dc:var({var})"{dash}/>')
        svg.append(f'<text class="dlabel" x="{x + 14}" y="{y + 25}" style="fill:var({var})">{E(name.upper())}</text>')
        svg.append(f'<text class="dcount" x="{x + w - 14}" y="{y + 25}" text-anchor="end">{k}</text>')
    sx, sy, sw = COLX[1] - 8, shelf_y, COLX[3] + CW + 8 - (COLX[1] - 8)
    svg.append(f'<rect class="district shelf" x="{sx}" y="{sy}" width="{sw}" height="{h - sy - 8:.0f}" rx="12" style="--dc:var(--d-hf)"/>')
    svg.append(f'<text class="dlabel" x="{sx + 14}" y="{sy + 24}" style="fill:var(--d-hf)">HUGGING FACE</text>')
    svg.append(f'<text class="dcount" x="{sx + sw - 14}" y="{sy + 24}" text-anchor="end">the heavy files · {sum(v["bytes"] for v in HF.values()) / 1e9:.1f} GB</text>')
    svg.append("</g><g class=\"edges\">")
    for a, b, kind, label in EDGES:
        if a not in shown or b not in shown:
            continue
        dv = "--d-hf" if kind == "hf" else DOMAINS[R[a]["domain"]][2]
        svg.append(f'<path class="edge {kind}" data-a="{E(a)}" data-b="{E(b)}" style="--dc:var({dv})" d="{edge_path(a, b, kind)}"><title>{E(a)} → {E(b.split("/")[-1])}: {E(label)}</title></path>')
    svg.append('</g><g class="tourpaths"></g><g class="nodes">')
    for n, rec in R.items():
        if n not in shown:
            continue
        x, y, w, hh, _ = pos[n]
        st = "work" if poster else rec["status"]
        var = DOMAINS[rec["domain"]][2]
        chips = []
        if st == "new":
            chips.append(("new", "NEW"))
        if not poster and (rec["fork"] or st == "forked"):
            chips.append(("fork", "FORK"))
        if "v2" in rec["tags"]:
            chips.append(("v2", "v2"))
        if any(t.startswith("mk") for t in rec["tags"]):
            chips.append(("mk", f"Mk.1–{len([t for t in rec['tags'] if t.startswith('mk')])}"))
        out = [f'<g class="node st-{st}" data-id="{E(n)}" tabindex="0" role="button" aria-label="{E(n)}, {E(DOMAINS[rec["domain"]][0])}" style="--dc:var({var})">',
               f'<rect class="pill" x="{x}" y="{y}" width="{w}" height="{hh}" rx="8"/>']
        cx, cy = x + 16, y + hh / 2
        out.append(f'<circle class="dot" cx="{cx}" cy="{cy}" r="5"/>')
        out.append(f'<text class="nname" x="{x + 30}" y="{cy + 4.6:.1f}">{E(n)}</text>')
        cxr = x + w - 8
        for c, label in reversed(chips):
            cwid = tw(label, 10) + 12
            cxr -= cwid
            out.append(f'<rect class="chip c-{c}" x="{cxr:.1f}" y="{cy - 9:.1f}" width="{cwid:.1f}" height="18" rx="4"/>')
            out.append(f'<text class="chipt c-{c}" x="{cxr + cwid / 2:.1f}" y="{cy + 3.6:.1f}" text-anchor="middle">{E(label)}</text>')
            cxr -= 4
        out.append(f'<circle class="ring" cx="{cx}" cy="{cy}" r="10"/>')
        out.append(f'<circle class="stepbg" cx="{x + w - 17}" cy="{cy}" r="10"/>')
        out.append(f'<text class="stepno" x="{x + w - 17}" y="{cy + 4:.1f}" text-anchor="middle"></text>')
        out.append("</g>")
        svg += out
    for k, v in HF.items():
        x, y, w, hh, _ = pos[k]
        pre, _, rest = v["short"].partition("-")
        svg.append(f'<g class="node hf" data-id="{E(k)}" tabindex="0" role="button" aria-label="{E(k)} on Hugging Face" style="--dc:var(--d-hf)">'
                   f'<rect class="pill" x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{hh}" rx="8"/>'
                   f'<ellipse class="disk" cx="{x + 20:.1f}" cy="{y + 18:.1f}" rx="9" ry="3.5"/>'
                   f'<path class="disk" d="M{x + 11:.1f},{y + 18:.1f} V{y + 29:.1f} A9,3.5 0 0 0 {x + 29:.1f},{y + 29:.1f} V{y + 18:.1f}"/>'
                   f'<text class="hfpre" x="{x + 36:.1f}" y="{y + 22:.1f}">{E(pre)}-</text>'
                   f'<text class="nname" x="{x + 12:.1f}" y="{y + 50:.1f}">{E(rest)}</text>'
                   f'<text class="hfmeta" x="{x + 12:.1f}" y="{y + 70:.1f}">{gb(v["bytes"])} · {v["files"]:,} files</text>'
                   f'<circle class="ring" cx="{x + 20:.1f}" cy="{y + 24:.1f}" r="0"/></g>')
    svg.append("</g></svg>")
    return "\n".join(svg), h, edge_path


MAP, H, edge_path = map_svg(poster=False)
POSTER_MAP, POSTER_H, _ = map_svg(poster=True)

# tour overlay paths, one per consecutive pair
edge_kind = {(a, b): k for a, b, k, _ in EDGES}
for t in TOURS:
    t["paths"] = []
    for (a, _), (b, _) in zip(t["steps"], t["steps"][1:]):
        k = edge_kind.get((a, b)) or edge_kind.get((b, a)) or "feeds"
        if (b, a) in edge_kind and (a, b) not in edge_kind:
            t["paths"].append(edge_path(b, a, k))
        else:
            t["paths"].append(edge_path(a, b, k))
    t["step_ids"] = [a for a, _ in t["steps"]]
    t["steps"] = [{"id": a, "text": s} for a, s in t["steps"]]

# ---------------------------------------------------------------- stats
today = dt.date.today()


def day(d: dt.date | str, year=True) -> str:
    d = dt.date.fromisoformat(d) if isinstance(d, str) else d
    return f"{d.day} {d.strftime('%b')}" + (f" {d.year}" if year else "")


BUILT = day(today)
dates = sorted(c["date"][:10] for r in R.values() for c in r["commits"])
RANGE = f"{day(SINCE, False)} to {day(dates[-1])}" if dates else day(SINCE)
pub = STATE["live"]
unmapped = sorted({r["name"] for r in pub} - set(R))
if unmapped:
    print("WARNING public repositories not on the map:", unmapped)
all_commits = sum(len(r["commits"]) for r in R.values())
touched = sum(1 for r in R.values() if r["commits"])
v2_tagged = [n for n, r in R.items() if "v2" in r["tags"]]
hf_bytes = sum(v["bytes"] for v in HF.values())
hf_files = sum(v["files"] for v in HF.values())
old_lic = [n for n, r in R.items() if r["old_licences"]]
new_repos = [n for n, r in R.items() if r["status"] == "new"]
STATS = [
    (f"{len(pub)}", "public repositories", "every one of them is on the map below"),
    (f"{all_commits}", "commits pushed", f"to {touched} repositories, {RANGE}"),
    (f"{len(new_repos)}", "new repositories", ", ".join(new_repos)),
    (f"{hf_bytes / 1e9:.1f} GB", "on Hugging Face", f"{hf_files:,} files in {len(HF)} repositories"),
    (f"{len(v2_tagged)}", "repositories tagged v2", "one hardware version, everywhere"),
]
stats_html = "".join(f'<div class="stat"><div class="sv">{E(v)}</div><div class="sl">{E(l)}</div><div class="sn">{E(n)}</div></div>' for v, l, n in STATS)

# ---------------------------------------------------------------- versions
ver_html = []
for v in VERSIONS:
    rows = "".join(f"<div class=\"vr\"><dt>{E(a)}</dt><dd>{E(b)}</dd></div>" for a, b in v["rows"])
    cur = " current" if v["id"] == "v2" else ""
    ver_html.append(f'<article class="ver{cur}"><div class="vimg"><img src="{v["img"]}" alt="{E(v["img_alt"])}" loading="lazy"></div>'
                    f'<div class="vbody"><div class="vhead"><span class="vname">{E(v["name"])}</span><span class="stamp">{E(v["status"])}</span></div>'
                    f'<p class="vwhat">{E(v["what"])}</p><dl>{rows}</dl></div></article>')
tag_links = " ".join(f'<a class="tagchip" href="https://github.com/Hyperspawn/{E(n)}/tree/v2">{E(n)}</a>' for n in v2_tagged)

# ---------------------------------------------------------------- Hugging Face bars
mx = max(v["bytes"] for v in HF.values())
hf_rows = []
for k, v in sorted(HF.items(), key=lambda kv: -kv[1]["bytes"]):
    size = f"{v['bytes'] / 1e9:.2f} GB"
    pct = max(v["bytes"] / mx * 100, 0.6)
    hf_rows.append(f'<a class="hfrow" href="{v["url"]}" data-tip="{E(k)}: {size}, {v["files"]:,} files. Fetched by {E(v["repo"])}.">'
                   f'<span class="hfname">{E(v["short"])}<small>{"model" if v["kind"] == "model" else "dataset"} · fetched by {E(v["repo"])}</small></span>'
                   f'<span class="hfbar"><span style="width:{pct:.2f}%"></span></span>'
                   f'<span class="hfval">{size}<small>{v["files"]:,} files</small></span></a>')

# ---------------------------------------------------------------- changelog
order = ["front", "hardware", "actuators", "sim", "learning", "media", "spare"]
STATUS_LABEL = {"new": "New", "work": "Work pushed", "licence": "Licence update", "forked": "Forked in",
                "unchanged": "Unchanged", "empty": "Empty"}
log = []
for dom in order:
    for n, r in sorted(((n, r) for n, r in R.items() if r["domain"] == dom and r["commits"]), key=lambda kv: -len(kv[1]["commits"])):
        items = "".join(f'<li><a href="{r["url"]}/commit/{c["sha"]}"><time>{c["date"][5:10].replace("-", "/")}</time>'
                        f'<span>{E(c["msg"])}</span><code>{c["sha"]}</code></a></li>' for c in r["commits"])
        log.append(f'<div class="logrepo" data-domain="{dom}" data-status="{r["status"]}" style="--dc:var({DOMAINS[dom][2]})">'
                   f'<button class="loghead" type="button" data-id="{E(n)}"><span class="ldot"></span><span class="lname">{E(n)}</span>'
                   f'<span class="lstat st-{r["status"]}">{STATUS_LABEL[r["status"]]}</span><span class="lcount">{len(r["commits"])}</span></button>'
                   f'<ol>{items}</ol></div>')
chips = "".join(f'<button class="fchip" type="button" data-f="{d}" style="--dc:var({DOMAINS[d][2]})" aria-pressed="false">{E(DOMAINS[d][0])}</button>'
                for d in order[:-1])

DATA = {"repos": R, "hf": HF, "domains": {k: {"name": v[0], "blurb": v[1], "var": v[2]} for k, v in DOMAINS.items()},
        "edges": [{"a": a, "b": b, "kind": k, "label": l} for a, b, k, l in EDGES], "tours": TOURS,
        "status": STATUS_LABEL}
data_json = json.dumps(DATA, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

tpl = (HERE / "template.html").read_text(encoding="utf-8")
page = (tpl.replace("{{MAP}}", MAP).replace("{{DATA}}", data_json).replace("{{STATS}}", stats_html)
        .replace("{{VERSIONS}}", "".join(ver_html)).replace("{{V2TAGS}}", tag_links)
        .replace("{{HFROWS}}", "".join(hf_rows)).replace("{{LOG}}", "".join(log)).replace("{{CHIPS}}", chips)
        .replace("{{N_COMMITS}}", str(all_commits)).replace("{{N_TOUCHED}}", str(touched))
        .replace("{{N_OLDLIC}}", str(len(old_lic))).replace("{{BUILT}}", BUILT).replace("{{RANGE}}", RANGE)
        .replace("{{TOURBTNS}}", "".join(f'<button class="tourbtn" type="button" data-tour="{t["id"]}"><b>{E(t["name"])}</b><span>{E(t["line"])}</span><i>{len(t["steps"])} stops</i></button>' for t in TOURS)))
assert "{{" not in page, page[page.index("{{"):page.index("{{") + 40]
(RENDER / "fragment.html").write_text(page, encoding="utf-8", newline="\n")

DESC = ("Every repository behind Dropbear, the open 3D-printed humanoid, on one map: how they fit together, "
        "four walk-throughs, the hardware versions, the heavy files and what changed.")
HEAD_HTML = (
    '<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
    '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
    f'<meta name="description" content="{E(DESC)}">\n'
    '<meta property="og:title" content="Hyperspawn Repository Map">\n'
    f'<meta property="og:description" content="{E(DESC)}">\n'
    f'<meta property="og:image" content="{SITE}readme/map.png">\n<meta property="og:url" content="{SITE}">\n'
    '<meta name="twitter:card" content="summary_large_image">\n'
    '<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 32 32%22%3E'
    '%3Crect width=%2232%22 height=%2232%22 rx=%226%22 fill=%22%230d0e11%22/%3E%3Ccircle cx=%229%22 cy=%2210%22 r=%224%22 fill=%22%23d95926%22/%3E'
    '%3Ccircle cx=%2223%22 cy=%2210%22 r=%224%22 fill=%22%23199e70%22/%3E%3Ccircle cx=%229%22 cy=%2222%22 r=%224%22 fill=%22%23d55181%22/%3E'
    '%3Ccircle cx=%2223%22 cy=%2222%22 r=%224%22 fill=%22%233987e5%22/%3E%3C/svg%3E">\n')
site = HEAD_HTML + page + "\n</html>\n"
(ROOT / "index.html").write_text(site, encoding="utf-8", newline="\n")

# ---------------------------------------------------------------- poster (static map for READMEs)
css = tpl[tpl.index("<style>") + 7:tpl.index("</style>")]
FONTS = '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Hubot+Sans:wght@400..800&family=Inter:wght@400;500;600;700&display=block">'
legend = (
    '<span><svg width="12" height="12"><circle cx="6" cy="6" r="5" fill="var(--muted)"/></svg>a repository, coloured by area</span>'
    '<span><svg width="26" height="10"><path d="M1 5 H25" stroke="var(--muted)" stroke-width="1.8"/></svg>feeds another one</span>'
    '<span><svg width="26" height="10"><path d="M1 5 H25" stroke="var(--muted)" stroke-width="1.8" stroke-dasharray="4 4"/></svg>fetches its heavy files</span>'
    '<span><svg width="24" height="16"><rect x="0.5" y="0.5" width="23" height="15" rx="4" fill="none" stroke="var(--fg)"/>'
    '<text x="12" y="11.5" text-anchor="middle" font-size="9.5" font-weight="700" fill="var(--fg)" font-family="Inter">v2</text></svg>tagged at hardware v2</span>')
poster = f"""<!doctype html><html><head><meta charset="utf-8">{FONTS}<style>{css}
html, body {{ margin: 0; background: transparent; }}
.poster {{ width: {W + 2 * 26 + 14:.0f}px; background: var(--bg); border-radius: 18px; padding: 24px 26px 20px; border: 1px solid var(--line); }}
.phead {{ display: flex; justify-content: space-between; align-items: end; gap: 24px; margin-bottom: 16px; }}
.phead h1 {{ font: 700 30px/1.05 var(--f-display); letter-spacing: -0.015em; margin-top: 12px; }}
.plegend {{ display: flex; flex-wrap: wrap; justify-content: flex-end; gap: 6px 18px; color: var(--muted); font-size: 12.5px; max-width: 560px; }}
.plegend span {{ display: inline-flex; align-items: center; gap: 7px; }}
.poster .mapbox {{ overflow: visible; }}
.poster .map {{ width: {W:.0f}px; min-width: 0; }}
.poster .map .edge.feeds {{ opacity: .55; stroke-width: 1.8; }}
.poster .map .edge.hf {{ opacity: .45; }}
.pfoot {{ display: flex; justify-content: space-between; gap: 20px; color: var(--faint); font-size: 12.5px; margin-top: 14px; }}
.pfoot b {{ color: var(--fg); font-weight: 600; }}
</style></head><body><div class="poster">
<div class="phead"><div><span class="stamp">Hyperspawn · {E(day(today).split(" ", 1)[1])}</span><h1>Every Dropbear repository, on one map</h1></div>
<div class="plegend">{legend}</div></div>
<div class="mapbox">{POSTER_MAP}</div>
<div class="pfoot"><span>Six areas and the heavy-file store. Each line is drawn from what a repository's README says it uses.</span><span>Interactive, with walk-throughs: <b>hyperspawn.github.io</b></span></div>
</div></body></html>"""
(RENDER / "poster.html").write_text(poster, encoding="utf-8", newline="\n")

# ---------------------------------------------------------------- cards (one per repository, for READMEs)
CARD_W, CARD_H, THUMB, CGAP, NCOL = 290, 100, 88, 24, 4
hf_of = {}
for a, b, k, _ in EDGES:
    if k == "hf" and a != "dropbear_rl":
        hf_of[a] = HF[b]
cards, boxes = [], {}
flat = [n for _, _, ns in CARD_GROUPS for n in ns]
for i, n in enumerate(flat):
    r = R[n]
    x = CGAP + (i % NCOL) * (CARD_W + CGAP)
    y = CGAP + (i // NCOL) * (CARD_H + CGAP)
    boxes[n] = (x, y, CARD_W, CARD_H)
    dom = r["domain"]
    img = r["img"]
    if img:
        thumb = f'<div class="th"><img src="../{E(img)}" alt=""></div>'
    else:
        thumb = f'<div class="th mono"><b>{E(MONO.get(n, n[:3].upper()))}</b></div>'
    ch = [f'<span class="dom">{E(CARD_AREA[dom])}</span>']
    if "v2" in r["tags"]:
        ch.append('<span class="c v2">v2</span>')
    if n in hf_of:
        ch.append(f'<span class="c">HF {gb(hf_of[n]["bytes"])}</span>')
    cards.append(f'<div class="card" style="left:{x}px;top:{y}px;--dc:{DOMAIN_HEX[dom]}">{thumb}'
                 f'<div class="tx"><div class="nm">{E(n)}</div><div class="ln">{E(CARD_LINE[n])}</div>'
                 f'<div class="ch">{"".join(ch)}</div></div></div>')
rows = (len(flat) + NCOL - 1) // NCOL
CARDS_W, CARDS_H = CGAP + NCOL * (CARD_W + CGAP), CGAP + rows * (CARD_H + CGAP)
cards_html = f"""<!doctype html><html><head><meta charset="utf-8">{FONTS}<style>
html, body {{ margin: 0; background: transparent; }}
body {{ position: relative; width: {CARDS_W}px; height: {CARDS_H}px; font-family: Inter, sans-serif; -webkit-font-smoothing: antialiased; }}
.card {{ position: absolute; width: {CARD_W}px; height: {CARD_H}px; box-sizing: border-box; display: flex; overflow: hidden;
  background: #14171d; border: 1px solid #2a303b; border-radius: 12px; }}
.th {{ width: {THUMB}px; height: 100%; flex: none; background: #08090b; border-right: 2px solid var(--dc); }}
.th img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
.th.mono {{ display: grid; place-items: center; background-color: #0d0e11;
  background-image: linear-gradient(#1d222b 1px, transparent 1px), linear-gradient(90deg, #1d222b 1px, transparent 1px); background-size: 11px 11px; }}
.th.mono b {{ font: 750 17px "Hubot Sans", sans-serif; color: var(--dc); letter-spacing: .02em; background: #0d0e11; padding: 2px 4px; }}
.tx {{ flex: 1; min-width: 0; padding: 9px 11px 8px 11px; display: flex; flex-direction: column; }}
.nm {{ font: 650 15px/1.2 "Hubot Sans", sans-serif; color: #e9ecf1; white-space: nowrap; }}
.ln {{ font: 400 11.5px/1.36 Inter, sans-serif; color: #a3abb9; margin-top: 3px; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }}
.ch {{ margin-top: auto; height: 17px; display: flex; gap: 6px; align-items: center; }}
.dom {{ white-space: nowrap; font: 650 9px/1 Inter, sans-serif; letter-spacing: .12em; text-transform: uppercase; color: var(--dc); margin-right: auto; }}
.c {{ white-space: nowrap; font: 650 9px/1 Inter, sans-serif; letter-spacing: .04em; color: #a3abb9; border: 1px solid #333b48; border-radius: 4px; padding: 3px 5px; }}
.c.v2 {{ color: #e9ecf1; border-color: #e9ecf1; }}
</style></head><body>{"".join(cards)}
<script>
document.fonts.ready.then(() => document.querySelectorAll(".nm").forEach(el => {{
  let s = 15; while (el.scrollWidth > el.clientWidth && s > 11) {{ s -= 0.5; el.style.fontSize = s + "px"; }}
}}));
</script></body></html>"""
(RENDER / "cards.html").write_text(cards_html, encoding="utf-8", newline="\n")
(RENDER / "cards.json").write_text(json.dumps({"size": [CARDS_W, CARDS_H], "boxes": boxes}), encoding="utf-8")

# ---------------------------------------------------------------- README block
def link(n):
    return f"[{n}]({GH}{n})"


md = ["<!-- org-map:start (generated by hyperspawn.github.io/src/build_page.py; edit there) -->",
      f'<a href="{SITE}"><img src="{RAW}readme/map.png" width="100%" alt="Map of every Dropbear repository: '
      'Dropbear at the top; hardware, actuators, simulation, learning and control, and media below; '
      'the Hugging Face store of heavy files at the bottom"></a>',
      "",
      f"**[Open the interactive map →]({SITE})** Hover a repository to see what it uses and what it feeds, "
      "or take one of the walk-throughs:",
      ""]
for t in TOURS:
    md.append(f"- **{t['name']}:** " + " → ".join(link(n) for n in t["step_ids"]))
md.append("")
for dom, title, names in CARD_GROUPS:
    title = title or DOMAINS[dom][0]
    blurb = "The robot, the build guide and this map." if dom == "front" else DOMAINS[dom][1]
    md.append(f"**{title}** · {blurb}")
    md.append("")
    md.append("<p>")
    for n in names:
        md.append(f'<a href="{GH}{n}"><img src="{RAW}readme/cards/{n}.png" width="32%" alt="{E(n)}: {E(CARD_LINE[n])}"></a>')
    md.append("</p>")
    md.append("")
hf_bits = " · ".join(f"[{v['short']}]({v['url']}) {gb(v['bytes'])}" for v in sorted(HF.values(), key=lambda v: -v["bytes"]))
md.append(f"**Heavy files on Hugging Face** ({hf_bytes / 1e9:.1f} GB): {hf_bits}. Each repository fetches its own "
          "with `python tools/fetch_data.py`, which checks every file against its SHA-256.")
md.append("<!-- org-map:end -->")
(ROOT / "readme" / "snippet.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")

print("ok", f"{len(site) / 1e3:.0f} kB", "map", f"{W:.0f}x{H:.0f}", "poster", f"{W:.0f}x{POSTER_H:.0f}",
      "commits", all_commits, "touched", touched, "range", RANGE, "v2", len(v2_tagged), "oldlic", len(old_lic),
      "hf", f"{hf_bytes / 1e9:.2f} GB", hf_files, "cards", len(flat), "public", len(pub))
