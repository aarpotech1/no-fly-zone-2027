"""NO FLY ZONE 2027 — her own in-house diagnostic.

Every AARPOTECH program carries one: she checks her own tools,
links, sensors, and state and reports plainly. If a check fails,
she says which one and why — and the recovery road is the fleet's:
the last good package (the zips built by build_package.py) is her
restore point; a bad state is caught here and the program restores
itself from its last good package rather than limping.

Run: python3 diagnostic.py
Detection only, like everything aboard her."""

import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

REQUIRED_FILES = [
    "no_fly_zone_2027.py",
    "no-fly-zone-2027-panel.html",
    "no-fly-zone-2027-cover.jpg",
    "stanley-brain.js",
    "build_package.py",
    "diagnostic.py",
    "LICENSE.txt",
    "CREDITS.txt",
    "README.txt",
    "BUILD-NOTES.txt",
    "icon-drone.svg",
    "icon-radar-sweep.svg",
    "icon-delivery-drone.svg",
    os.path.join("remote-id-core", "LICENSE"),
]
STAN_MASTER = os.path.expanduser("~/workspace/Stan 1000/stanley-brain.js")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    lines = []
    ok = True

    def check(name, passed, detail):
        nonlocal ok
        if not passed:
            ok = False
        lines.append(f"[{'PASS' if passed else 'FAIL'}] {name} — {detail}")

    lines.append("NO FLY ZONE 2027 — IN-HOUSE DIAGNOSTIC")
    lines.append("")

    missing = [f for f in REQUIRED_FILES
               if not os.path.isfile(os.path.join(HERE, f))]
    check("Package files", not missing,
          "all aboard" if not missing else f"missing: {', '.join(missing)}")

    # Stan's brain: the copy aboard must match the Stan 1000 master
    # (the one-way merge). His learning folder is never read here.
    brain_here = os.path.join(HERE, "stanley-brain.js")
    if os.path.isfile(STAN_MASTER) and os.path.isfile(brain_here):
        same = sha256(STAN_MASTER) == sha256(brain_here)
        check("Stan's brain copy", same,
              "identical to the Stan 1000 master (one-way merge intact)"
              if same else "DIFFERS from the master — re-run build_package.py "
                           "to re-merge from Stan 1000")
    else:
        check("Stan's brain copy", os.path.isfile(brain_here),
              "master not reachable from this machine; aboard copy present"
              if os.path.isfile(brain_here) else "brain copy missing")

    # Source readability: our own files must be readable source, no
    # black boxes — the house code rule.
    unreadable = []
    for f in ("no_fly_zone_2027.py", "no-fly-zone-2027-panel.html"):
        p = os.path.join(HERE, f)
        try:
            with open(p, encoding="utf-8") as fh:
                text = fh.read()
            if len(text) < 1000:
                unreadable.append(f"{f} (suspiciously small)")
        except Exception as ex:
            unreadable.append(f"{f} ({ex})")
    check("Readable source", not unreadable,
          "program and panel read as plain source"
          if not unreadable else "; ".join(unreadable))

    # The decoder heart: self-test against the standard's shapes —
    # encode a Basic ID + Location by hand, decode, compare.
    try:
        import no_fly_zone_2027 as nfz
        basic = bytearray(25)
        basic[0] = 0x02                      # type 0, protocol v2
        basic[1] = (1 << 4) | 2              # serial-number ID, multirotor
        basic[2:2 + 17] = b"AARPOTECH-TEST-01"
        loc = bytearray(25)
        loc[0] = 0x12                        # type 1, protocol v2
        loc[1] = 0x00                        # flags: no EW segment, slow scale
        loc[2] = 90                          # heading 90 degrees
        loc[3] = 40                          # 40 * 0.25 = 10 m/s
        loc[4] = 0
        import struct as _s
        loc[5:9] = _s.pack("<i", int(42.6915 * 1e7))
        loc[9:13] = _s.pack("<i", int(-84.5484 * 1e7))
        loc[13:15] = _s.pack("<H", int((120.0 + 1000) * 2))
        loc[15:17] = _s.pack("<H", int((118.0 + 1000) * 2))
        loc[17:19] = _s.pack("<H", int((30.0 + 1000) * 2))
        pack = bytes([0xF1, 50, 25]) + bytes(basic) + bytes(loc)
        decoded = nfz.decode_odid_pack(pack)
        kinds = [d["kind"] for d in decoded]
        b = next((d for d in decoded if d["kind"] == "Basic ID"), None)
        l = next((d for d in decoded if d["kind"] == "Location/Vector"), None)
        good = (b and b["id"] == "AARPOTECH-TEST-01"
                and l and abs(l["lat"] - 42.6915) < 1e-5
                and abs(l["lon"] - (-84.5484)) < 1e-5
                and l["direction_deg"] == 90
                and abs(l["speed_h_mps"] - 10.0) < 0.01
                and abs(l["alt_baro_m"] - 120.0) < 0.6)
        check("Remote ID decoder", bool(good),
              f"self-test pack decoded ({', '.join(kinds)})"
              if good else f"self-test mismatch: {decoded}")
    except Exception as ex:
        check("Remote ID decoder", False, f"self-test errored ({ex})")

    # The roads, as this machine truly finds them.
    try:
        import no_fly_zone_2027 as nfz
        nets, road = nfz.wifi_scan()
        check("Wi-Fi road", True,
              road if nets is None else
              f"{road}: {len(nets)} networks, "
              f"{sum(1 for n in nets if n['flags'])} drone-shaped")
        st = nfz.sdr_status()
        check("SDR road (optional)", True,
              f"dongle: {'yes' if st['dongle'] else 'none found'}; "
              f"tools: {', '.join(st['tools']) or 'none'}; "
              f"local dump1090 file: {st['local_file'] or 'none'} "
              f"— optional ears; absence dims nothing")
        data = nfz.fetch()
        if data is None:
            check("ADS-B feed", False,
                  "adsb.lol and adsb.fi both silent from this machine "
                  "right now — nothing counted")
        else:
            cs = nfz.contacts(data)
            check("ADS-B feed", True,
                  f"live — {len(cs)} aircraft within {nfz.WATCH_NM} nm")
    except Exception as ex:
        check("Roads", False, f"road checks errored ({ex})")

    lines.append("")
    lines.append("STATE: " + ("ALL CHECKS PASS — she stands ready."
                               if ok else
                               "CHECKS FAILED — restore from the last good "
                               "package (no-fly-zone-2027-full.zip) and re-run."))
    print("\n".join(lines))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
