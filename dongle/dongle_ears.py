"""THE DONGLE ATTACHMENT — the SDR ears of No Fly Zone 2027,
by Captain Rick. An AARPOTECH program.

THE DEAL, IN THE CAPTAIN'S WORDS:
The attachment is FREE with the program. The dongle hardware
itself you buy from third-party sources — we don't sell the
hardware. This folder is the attachment: the code road that
drives the ears. No charge, no catch.

WHAT THE ATTACHMENT IS
The SDR-ear road of No Fly Zone 2027, lifted whole out of the
main program (no_fly_zone_2027.py — the same code, the same
words) so it rides in its own folder and runs on its own:

    python3 dongle_ears.py

It reports, honestly, what this machine truly has: whether an
RTL-SDR class dongle (RTL2832U + tuner, ~$38-40 from third-party
sellers per the house antenna study) is plugged in, which SDR
tools are aboard (rtl_test / rtl_433 / rtl_adsb / dump1090), and
— where dump1090 is already running on the machine — every
aircraft your own antenna hears, read from dump1090's local
aircraft file. Real contacts off your own antenna: no network
feed involved.

THE HONEST LIMITS (the same ones the main program states)
- An RTL-SDR class dongle hears the raw radio itself: 1090 MHz
  ADS-B straight off the air with dump1090. The 2.4 GHz band
  where Remote ID and drone links live is a different, dearer
  radio; we claim only what the common dongle truly does.
- This attachment DETECTS the dongle and its tools and READS a
  running dump1090's file. It does not start the radio itself.
- A web browser cannot drive a USB dongle — this is a desktop
  Python road. On Android, RTL-SDR works over USB-OTG with
  native drivers — a native road, noted, not claimed here.
- The dongle ears are OPTIONAL, never required: No Fly Zone 2027
  runs her full watch without them. Where one is plugged in,
  her hearing widens, and the face says so.

DETECTION ONLY — the law of the whole build. This attachment
detects, names, and reports aircraft. It never intercepts, jams,
takes over, or touches another aircraft. It only listens to what
aircraft broadcast about themselves in the open.

Python standard library only — Windows, Linux, macOS.
Licensed under the AARPOTECH Attribution License — see the
LICENSE.txt in the program's main folder.
"""

import json
import math
import shutil
import subprocess

# Home: the Lansing/Holt ground Captain Rick stands on — the same
# home the main program measures from, so the attachment's ranges
# and bearings read the same as hers.
HOME_LAT, HOME_LON = 42.6915, -84.5484


def haversine_mi(lat1, lon1, lat2, lon2):
    R = 3958.8  # Earth radius, miles
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * R * math.asin(math.sqrt(a))


def bearing_deg(lat1, lon1, lat2, lon2):
    """Compass bearing from point 1 to point 2, degrees clockwise
    from north — the same number the feed carries as 'dir'."""
    dl = math.radians(lon2 - lon1)
    p1, p2 = math.radians(lat1), math.radians(lat2)
    x = math.sin(dl) * math.cos(p2)
    y = math.cos(p1) * math.sin(p2) - math.sin(p1) * math.cos(p2) * math.cos(dl)
    return (math.degrees(math.atan2(x, y)) + 360) % 360


def fmt(c):
    alt = ("on the ground" if c["on_ground"]
           else f"{c['alt_ft']:,.0f} ft" if c["alt_ft"] is not None
           else "altitude not broadcast")
    gs = f"{c['gs_kt']:.0f} kt" if c["gs_kt"] is not None else "speed not broadcast"
    trk = f"heading {c['track']:.0f}°" if c["track"] is not None else "heading not broadcast"
    return (f"{c['flight']} — {c['reg']} — {c['type']} — "
            f"{c['dst_nm']:.1f} nm out, bearing {c['bearing']:.0f}° — "
            f"{alt} — {gs} — {trk}")


# ------------------------------------------------------------------
# THE SDR / DONGLE ROAD — the widest ear, where the platform allows.
# An RTL-SDR class dongle (RTL2832U + tuner, ~$38-40 per the house
# antenna study) hears the raw radio itself: 1090 MHz ADS-B straight
# off the air with dump1090, and — with the right decoder — the
# 2.4 GHz band where Remote ID and drone links live is a different,
# dearer radio; we claim only what the common dongle truly does.
# This program's road: detect the dongle and its tools honestly,
# and where dump1090 is already running on the machine, read ITS
# local aircraft file — real contacts heard by your own antenna,
# no network feed involved.
# - Browser panel: cannot drive a USB dongle (no web road to an
#   RTL-SDR from a page) — the panel's SDR deck says so plainly.
# - Android: RTL-SDR works over USB-OTG with native drivers — a
#   native road, noted, not claimed here.

RTLSDR_USB_IDS = {"0bda:2838", "0bda:2832", "0bda:283a", "0bda:28a9"}
DUMP1090_FILES = [
    "/run/dump1090-fa/aircraft.json",
    "/run/dump1090/aircraft.json",
    "/tmp/dump1090/aircraft.json",
]


def sdr_status():
    """What SDR hardware and tools this machine truly has.
    Returns a dict: dongle (bool/None), tools (name->path), local_file
    (path or None). Detection only — nothing is started or driven."""
    tools = {}
    for name in ("rtl_test", "rtl_433", "rtl_adsb", "dump1090", "dump1090-fa"):
        path = shutil.which(name)
        if path:
            tools[name] = path
    dongle = None
    # Linux USB sysfs: vendor:product pairs, no privileges needed.
    try:
        import glob as _glob
        seen_ids = set()
        for f in _glob.glob("/sys/bus/usb/devices/*/idVendor"):
            try:
                with open(f) as fh:
                    vendor = fh.read().strip()
                with open(f.replace("idVendor", "idProduct")) as fh:
                    product = fh.read().strip()
                seen_ids.add(f"{vendor}:{product}")
            except Exception:
                continue
        if seen_ids:
            dongle = bool(seen_ids & RTLSDR_USB_IDS)
    except Exception:
        dongle = None
    if dongle is None and shutil.which("lsusb"):
        try:
            out = subprocess.run(["lsusb"], capture_output=True,
                                 text=True, timeout=15).stdout.lower()
            dongle = any(uid in out for uid in RTLSDR_USB_IDS)
        except Exception:
            dongle = None
    local_file = None
    for path in DUMP1090_FILES:
        try:
            with open(path) as fh:
                json.load(fh)
            local_file = path
            break
        except Exception:
            continue
    return {"dongle": dongle, "tools": tools, "local_file": local_file}


def sdr_local_contacts():
    """Contacts from a locally running dump1090's aircraft file —
    heard by the dongle on this machine. Returns (contacts, path)
    or (None, None). dump1090's shape differs from the feed's, so
    it is normalized here, honestly, field by field."""
    st = sdr_status()
    if not st["local_file"]:
        return None, None
    with open(st["local_file"]) as fh:
        data = json.load(fh)
    out = []
    for a in data.get("aircraft") or []:
        lat, lon = a.get("lat"), a.get("lon")
        if lat is None or lon is None:
            continue
        alt = a.get("alt_baro")
        if alt == "ground":
            alt_ft, on_ground = 0, True
        elif isinstance(alt, (int, float)):
            alt_ft, on_ground = alt, False
        else:
            alt_ft, on_ground = None, False
        out.append({
            "hex": a.get("hex"),
            "flight": (a.get("flight") or "").strip() or "no callsign broadcast",
            "reg": "via local SDR (registration not in dump1090 file)",
            "type_code": None,
            "type": "type via local SDR (not in dump1090 file)",
            "alt_ft": alt_ft, "on_ground": on_ground,
            "gs_kt": a.get("gs"), "track": a.get("track"),
            "dst_nm": haversine_mi(HOME_LAT, HOME_LON, lat, lon) / 1.15078,
            "bearing": bearing_deg(HOME_LAT, HOME_LON, lat, lon),
            "lat": lat, "lon": lon, "squawk": a.get("squawk"),
        })
    out.sort(key=lambda c: c["dst_nm"])
    return out, st["local_file"]


def sdr_report():
    st = sdr_status()
    lines = []
    if st["dongle"] is True:
        lines.append("SDR ROAD: an RTL-SDR class dongle is plugged into "
                     "this machine.")
    elif st["dongle"] is False:
        lines.append("SDR ROAD: no RTL-SDR class dongle found on this "
                     "machine's USB bus.")
    else:
        lines.append("SDR ROAD: this machine gives no USB road to check "
                     "for a dongle (checked sysfs and lsusb).")
    if st["tools"]:
        lines.append("SDR tools aboard: " + ", ".join(
            f"{k} ({v})" for k, v in sorted(st["tools"].items())))
    else:
        lines.append("SDR tools aboard: none found (rtl_test / rtl_433 / "
                     "rtl_adsb / dump1090 not on this machine).")
    if st["local_file"]:
        cs, _ = sdr_local_contacts()
        lines.append(f"LOCAL EARS: dump1090 is running here ({st['local_file']}) "
                     f"— {len(cs)} aircraft heard by your own antenna:")
        for c in cs:
            lines.append(f"  {fmt(c)}")
    else:
        lines.append("LOCAL EARS: no running dump1090 aircraft file found — "
                     "the dongle road is dark until dump1090 runs here. "
                     "This program detects the road; it does not start "
                     "the radio itself.")
    return "\n".join(lines)


if __name__ == "__main__":
    print("THE DONGLE ATTACHMENT — free with No Fly Zone 2027.")
    print("The dongle hardware itself you buy from third-party "
          "sources — we don't sell the hardware.")
    print()
    print(sdr_report())
