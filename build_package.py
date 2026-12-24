"""NO FLY ZONE 2027 — her batch/build file.

One build, three editions, per Captain Rick's rulings:
  1. THE STAND-ALONE PROGRAM (she stands on her own — her own
     folder, package, and screen; she is NOT a deck or an option
     inside any other program).
  2. THE DEMO (house rule: all demos have no brain — the watch
     without Stan: sweep, contacts, roads, log, sounds; no
     stanley-brain.js, no Stan deck, no Stan voice).
  3. THE TRICORDER ADD-ON EDITION (the fleet pattern, like Stan
     Talks to Ghost beside the Ghost Detector: her panel packaged
     as a plug-in add-on that stands BESIDE Captain Rick's Personal
     Tricorder — never a built-in deck inside her).

The build also performs the merges and assemblies:
  - Stan's brain: copied ONE WAY from the Stan 1000 master
    (~/workspace/Stan 1000/stanley-brain.js), SHA-256 verified.
    Stan's learning folder is never read, never copied.
  - The decoder heart: OpenDroneID core C library (Apache-2.0)
    copied from the hunt materials into remote-id-core/, license
    aboard.
  - Face glyphs: Tabler drone (MIT), game-icons radar-sweep and
    delivery-drone (CC BY 3.0) copied from the hunt materials.
  - Update mode: the fleet standard — the owner chooses AUTOMATIC
    or MANUAL updates for his programs; this build file is the
    manual road, and a program restores itself from its last good
    package (these zips) when its diagnostic catches a bad state.

Run: python3 build_package.py
Writes: no-fly-zone-2027-full.zip, no-fly-zone-2027-demo.zip,
no-fly-zone-2027-tricorder-addon.zip, and the edition folders."""

import hashlib
import os
import re
import shutil
import subprocess
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
MASTER_BRAIN = os.path.expanduser("~/workspace/Stan 1000/stanley-brain.js")
MATERIALS = os.path.join(HERE, "materials")
CORE_SRC = os.path.join(MATERIALS, "github", "opendroneid-core-c")
VERSION = "1.0"


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def strip_block(text, start_marker, end_marker):
    """Remove a marked span, markers included. Raises if absent —
    a build that silently ships the wrong edition is worse than a
    build that stops."""
    i = text.index(start_marker)
    j = text.index(end_marker) + len(end_marker)
    return text[:i] + text[j:]


def make_demo_panel(full_html):
    """The demo: the watch without Stan (house rule — no brain)."""
    t = full_html
    # Remove Stan's deck, his voice switch, and his brain script tag.
    t = strip_block(t, "<!--STAN-START-->", "<!--STAN-END-->")
    t = strip_block(t, "<!--STAN-CONTROL-START-->", "<!--STAN-CONTROL-END-->")
    t = strip_block(t, "<!--STAN-SCRIPT-START-->", "<!--STAN-SCRIPT-END-->")
    # Replace Stan's JS with a log-only stub: the watch still logs
    # its callouts as WATCH lines; no bank, no voice, no Stan.
    i = t.index("/*STAN-JS-START*/")
    j = t.index("/*STAN-JS-END*/") + len("/*STAN-JS-END*/")
    stub = (
        "      // DEMO BUILD — no brain aboard (house rule: all demos\n"
        "      // have no brain). Stan is not in the demo: no bank, no\n"
        "      // voice. The watch's own callouts go to the session log.\n"
        "      function stanSay(text, speak) { log(\"WATCH: \" + text); }\n"
        "      function stanAnswer(q) { return \"\"; }\n"
    )
    t = t[:i] + stub + t[j:]
    # The diagnostic's Stan row becomes the demo's honest row.
    t = re.sub(r"/\*__STAN_DIAG__\*/row\(\"STAN'S BRAIN:\".*?ashore\.\"\);",
               'row("EDITION:", "DEMO — no brain aboard, by the house rule. '
               'Stan rides the full build only.");', t, flags=re.S)
    # Plate and voice lines for the demo.
    t = t.replace("STANDBY — STAN IS ON THE BRIDGE. PRESS START SKY WATCH.",
                  "STANDBY — DEMO BUILD (NO BRAIN). PRESS START SKY WATCH.")
    t = t.replace('<div class="byline">by Captain Rick</div>',
                  '<div class="byline">by Captain Rick</div>\n'
                  '        <div class="sub" style="color:var(--amber)">'
                  'DEMO EDITION — NO BRAIN ABOARD</div>')
    t = t.replace("No sweep yet. Press START SKY WATCH and Stan will call what he finds.",
                  "No sweep yet. Press START SKY WATCH.")
    t = t.replace("Stan will not dress a blocked feed as an empty sky.",
                  "The watch will not dress a blocked feed as an empty sky.")
    t = t.replace("The feed answered and the sky inside 25 nm reads empty this pass. Stan keeps watching.",
                  "The feed answered and the sky inside 25 nm reads empty this pass. The watch keeps watching.")
    t = t.replace('log("No Fly Zone 2027 panel opened. Stan aboard. Detection only.");',
                  'log("No Fly Zone 2027 DEMO panel opened. No brain aboard. Detection only.");')
    t = t.replace("Stan's brain merged one-way from the Stan 1000 master; his learning never travels.",
                  "Demo edition: no brain aboard. The full build carries Stan.")
    return t


def make_addon_panel(full_html):
    """The Tricorder add-on edition: the same watch, framed as the
    plug-in that stands beside the Tricorder."""
    t = full_html
    t = t.replace(
        "Captain Rick's drone detector &middot; sky watch &middot; detection only",
        "Captain Rick's drone detector &middot; TRICORDER ADD-ON EDITION &middot; detection only")
    plug_note = (
        '      <section class="well">\n'
        '        <h2>Add-On Standing Orders</h2>\n'
        '        <div class="line">This is the TRICORDER ADD-ON EDITION of '
        'No Fly Zone 2027. She plugs in ALONGSIDE Captain Rick\'s Personal '
        'Tricorder — a separate add-on piece with her own picture, her own '
        'scan map, and her own watch, the way Stan Talks to Ghost stands '
        'beside the Ghost Detector. She is NOT a deck inside the Tricorder '
        'and never becomes one; the Tricorder stands as she is, and this '
        'watch stands beside her. The stand-alone edition of No Fly Zone '
        '2027 is the same watch in her own package.</div>\n'
        '      </section>\n')
    anchor = '      <section class="well">\n        <h2>The Roads'
    t = t.replace(anchor, plug_note + anchor, 1)
    return t


def write_zip(path, entries):
    """entries: list of (arcname, source_path)."""
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for arc, src in entries:
            z.write(src, arc)
    return os.path.getsize(path)


def main():
    log = []

    # --- 1. Merge Stan's brain, one way, hash-verified -------------
    dst_brain = os.path.join(HERE, "stanley-brain.js")
    if not os.path.isfile(MASTER_BRAIN):
        print("BUILD STOPPED: Stan 1000 master brain not found at "
              + MASTER_BRAIN)
        return 1
    shutil.copyfile(MASTER_BRAIN, dst_brain)
    same = sha256(MASTER_BRAIN) == sha256(dst_brain)
    log.append(f"Stan's brain merged from Stan 1000 master — "
               f"SHA-256 {'MATCH' if same else 'MISMATCH'} "
               f"({os.path.getsize(dst_brain):,} B). His learning folder "
               f"was not read or copied.")
    if not same:
        print("BUILD STOPPED: brain copy hash mismatch.")
        return 1

    # --- 2. The decoder heart aboard --------------------------------
    core_dst = os.path.join(HERE, "remote-id-core")
    if os.path.isdir(core_dst):
        shutil.rmtree(core_dst)
    shutil.copytree(CORE_SRC, core_dst,
                    ignore=shutil.ignore_patterns(".git"))
    core_files = sum(len(fs) for _, _, fs in os.walk(core_dst))
    log.append(f"Remote ID decoder heart aboard: OpenDroneID core C "
               f"(Apache-2.0), {core_files} files in remote-id-core/, "
               f"LICENSE at its root.")

    # --- 3. Face glyphs ----------------------------------------------
    icons = [
        (os.path.join(MATERIALS, "icons", "tabler", "drone.svg"),
         "icon-drone.svg"),
        (os.path.join(MATERIALS, "icons", "game-icons", "radar-sweep.svg"),
         "icon-radar-sweep.svg"),
        (os.path.join(MATERIALS, "icons", "game-icons", "delivery-drone.svg"),
         "icon-delivery-drone.svg"),
    ]
    for src, name in icons:
        shutil.copyfile(src, os.path.join(HERE, name))
    log.append("Face glyphs aboard: icon-drone.svg (Tabler, MIT), "
               "icon-radar-sweep.svg + icon-delivery-drone.svg "
               "(game-icons.net, CC BY 3.0).")

    # --- 4. Editions --------------------------------------------------
    with open(os.path.join(HERE, "no-fly-zone-2027-panel.html"),
              encoding="utf-8") as fh:
        full_html = fh.read()

    demo_dir = os.path.join(HERE, "demo")
    os.makedirs(demo_dir, exist_ok=True)
    demo_html = make_demo_panel(full_html)
    demo_panel_path = os.path.join(demo_dir, "no-fly-zone-2027-panel.html")
    with open(demo_panel_path, "w", encoding="utf-8") as fh:
        fh.write(demo_html)
    for name in ("no-fly-zone-2027-cover.jpg", "icon-drone.svg",
                 "icon-radar-sweep.svg", "icon-delivery-drone.svg"):
        shutil.copyfile(os.path.join(HERE, name), os.path.join(demo_dir, name))
    log.append(f"Demo edition written ({len(demo_html):,} B panel) — "
               f"Stan blocks stripped, brain script tag removed, "
               f"log-only stub in place.")

    addon_dir = os.path.join(HERE, "tricorder-addon")
    os.makedirs(addon_dir, exist_ok=True)
    addon_html = make_addon_panel(full_html)
    addon_panel_path = os.path.join(addon_dir, "no-fly-zone-2027-panel.html")
    with open(addon_panel_path, "w", encoding="utf-8") as fh:
        fh.write(addon_html)
    for name in ("no-fly-zone-2027-cover.jpg", "icon-drone.svg",
                 "icon-radar-sweep.svg", "icon-delivery-drone.svg",
                 "stanley-brain.js"):
        shutil.copyfile(os.path.join(HERE, name), os.path.join(addon_dir, name))
    log.append(f"Tricorder add-on edition written ({len(addon_html):,} B "
               f"panel) — same watch, add-on standing orders aboard.")

    # --- 5. Syntax gates ----------------------------------------------
    for py in ("no_fly_zone_2027.py", "diagnostic.py", "build_package.py",
               os.path.join("dongle", "dongle_ears.py")):
        r = subprocess.run([sys.executable, "-m", "py_compile",
                            os.path.join(HERE, py)],
                           capture_output=True, text=True)
        if r.returncode != 0:
            print(f"BUILD STOPPED: {py} does not compile:\n{r.stderr}")
            return 1
    log.append("Python gates: no_fly_zone_2027.py, diagnostic.py, "
               "build_package.py all compile clean.")
    if shutil.which("node"):
        for label, html in (("full", full_html), ("demo", demo_html),
                            ("addon", addon_html)):
            scripts = re.findall(r"<script>(.*?)</script>", html, re.S)
            for i, s in enumerate(scripts):
                tmp = os.path.join(HERE, f"_check_{label}_{i}.js")
                with open(tmp, "w", encoding="utf-8") as fh:
                    fh.write(s)
                r = subprocess.run(["node", "--check", tmp],
                                   capture_output=True, text=True)
                os.remove(tmp)
                if r.returncode != 0:
                    print(f"BUILD STOPPED: {label} panel script {i} fails "
                          f"node --check:\n{r.stderr}")
                    return 1
            log.append(f"Panel gate ({label}): {len(scripts)} inline "
                       f"script(s) pass node --check.")

    # --- 6. Packages ----------------------------------------------------
    common_docs = ["LICENSE.txt", "CREDITS.txt", "README.txt", "BUILD-NOTES.txt"]
    full_entries = [
        ("no-fly-zone-2027-panel.html", os.path.join(HERE, "no-fly-zone-2027-panel.html")),
        ("no_fly_zone_2027.py", os.path.join(HERE, "no_fly_zone_2027.py")),
        ("diagnostic.py", os.path.join(HERE, "diagnostic.py")),
        ("build_package.py", os.path.join(HERE, "build_package.py")),
        ("stanley-brain.js", dst_brain),
        ("no-fly-zone-2027-cover.jpg", os.path.join(HERE, "no-fly-zone-2027-cover.jpg")),
        ("icon-drone.svg", os.path.join(HERE, "icon-drone.svg")),
        ("icon-radar-sweep.svg", os.path.join(HERE, "icon-radar-sweep.svg")),
        ("icon-delivery-drone.svg", os.path.join(HERE, "icon-delivery-drone.svg")),
    ] + [(d, os.path.join(HERE, d)) for d in common_docs]
    for root, _, files in os.walk(core_dst):
        for f in files:
            p = os.path.join(root, f)
            full_entries.append((os.path.relpath(p, HERE), p))
    # The dongle attachment — FREE with the program (the Captain's
    # term): the dongle/ folder rides in the full package at no
    # charge. The dongle hardware itself is bought from
    # third-party sources; we don't sell the hardware.
    dongle_dir = os.path.join(HERE, "dongle")
    dongle_count = 0
    for root, _, files in os.walk(dongle_dir):
        for f in files:
            if f.endswith(".pyc") or "__pycache__" in root:
                continue
            p = os.path.join(root, f)
            full_entries.append((os.path.relpath(p, HERE), p))
            dongle_count += 1
    log.append(f"Dongle attachment aboard the FULL package: dongle/ "
               f"({dongle_count} files) — free with the program; the "
               f"hardware is third-party, we don't sell it.")
    size = write_zip(os.path.join(HERE, "no-fly-zone-2027-full.zip"), full_entries)
    log.append(f"FULL package: no-fly-zone-2027-full.zip — "
               f"{len(full_entries)} entries, {size:,} B.")

    demo_entries = [
        ("no-fly-zone-2027-panel.html", demo_panel_path),
        ("no-fly-zone-2027-cover.jpg", os.path.join(demo_dir, "no-fly-zone-2027-cover.jpg")),
        ("icon-drone.svg", os.path.join(demo_dir, "icon-drone.svg")),
        ("icon-radar-sweep.svg", os.path.join(demo_dir, "icon-radar-sweep.svg")),
        ("icon-delivery-drone.svg", os.path.join(demo_dir, "icon-delivery-drone.svg")),
        ("README.txt", os.path.join(demo_dir, "README.txt")),
        ("LICENSE.txt", os.path.join(HERE, "LICENSE.txt")),
    ]
    size = write_zip(os.path.join(HERE, "no-fly-zone-2027-demo.zip"), demo_entries)
    log.append(f"DEMO package: no-fly-zone-2027-demo.zip — "
               f"{len(demo_entries)} entries, {size:,} B. No brain aboard.")

    addon_entries = [
        ("no-fly-zone-2027-panel.html", addon_panel_path),
        ("no-fly-zone-2027-cover.jpg", os.path.join(addon_dir, "no-fly-zone-2027-cover.jpg")),
        ("icon-drone.svg", os.path.join(addon_dir, "icon-drone.svg")),
        ("icon-radar-sweep.svg", os.path.join(addon_dir, "icon-radar-sweep.svg")),
        ("icon-delivery-drone.svg", os.path.join(addon_dir, "icon-delivery-drone.svg")),
        ("stanley-brain.js", os.path.join(addon_dir, "stanley-brain.js")),
        ("README.txt", os.path.join(addon_dir, "README.txt")),
        ("LICENSE.txt", os.path.join(HERE, "LICENSE.txt")),
    ]
    size = write_zip(os.path.join(HERE, "no-fly-zone-2027-tricorder-addon.zip"),
                     addon_entries)
    log.append(f"ADD-ON package: no-fly-zone-2027-tricorder-addon.zip — "
               f"{len(addon_entries)} entries, {size:,} B.")

    print("\n".join(log))
    print(f"BUILD COMPLETE — No Fly Zone 2027 v{VERSION}, three editions.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
