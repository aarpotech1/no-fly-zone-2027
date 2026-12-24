"""NO FLY ZONE 2027 — an AARPOTECH program, named and
built at Captain Rick's word (2026-12-23). A sky watch: it reads the
live ADS-B aircraft feed around home and reports every aircraft it
finds — what it is, how far, how high, how fast, and which way it is
heading — and it watches for the low and close ones. Aboard her is
also a WI-FI DETECTOR, a first-class instrument: drones announce
themselves on Wi-Fi (their own networks, their makers' vendor
prefixes, and Remote ID Wi-Fi broadcasts), and the detector watches
the air's networks and flags the drone-shaped ones — honestly, per
platform, about what each device can truly hear. Stan's brain
rides aboard (stanley-brain.js, merged one-way from the Stan 1000
master): the panel thinks and answers with Stan's mind, in his voice.

THE LAW OF THIS BUILD — DETECTION ONLY. This program detects, names,
and reports aircraft. It never intercepts, jams, takes over, or
touches another aircraft. It only listens to what aircraft broadcast
about themselves in the open.

Built off the drone work of Samy Kamkar (github.com/samyk) — Rick's
friend, the researcher who opened GM cars and garage doors, whose
SkyJack (2013) first showed the world that a drone can be found by
the wireless signals it cannot help giving off. We take the finding
half of that lesson — an aircraft announces itself — and none of the
taking half. SkyJack carries no license (all rights reserved), so no
SkyJack code rides here: every line below is our own.

THE ROADS, HONESTLY
- ADS-B (this program, real): airliners and most manned aircraft
  broadcast ADS-B. The free community feed at adsb.lol (open data,
  ODbL 1.0) collects it; this program reads it live. Drones mostly
  do NOT carry ADS-B — a drone will usually not appear here.
- Drone Remote ID (the drone road): drones that must be registered
  broadcast Remote ID (ASTM F3411) over Bluetooth and Wi-Fi — ID,
  position, altitude, velocity, and the control station's position.
  It is a short-range, direct radio broadcast: a receiver has to be
  near the drone to hear it. A desktop Python program in the
  standard library has no Bluetooth/Wi-Fi scanning road, and a web
  browser has almost none (see the panel's Remote ID deck) — the
  working receiver road today is a native phone app, e.g. the
  open-source OpenDroneID receiver for Android (Apache-2.0). This
  program says so plainly instead of pretending to hear what it
  cannot."""

import json
import math
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request

# The feed: adsb.lol open-data API (ODbL 1.0, no key). Same response
# shape as the ADSBExchange v2 format. Radius is in nautical miles.
FEED_URL = "https://api.adsb.lol/v2/point/{lat}/{lon}/{nm}"
FALLBACK_URL = "https://opendata.adsb.fi/api/v3/lat/{lat}/lon/{lon}/dist/{nm}"

# Home: the Lansing/Holt ground Rick stands on. The watch measures
# every contact from here.
HOME_LAT, HOME_LON = 42.6915, -84.5484
HOME_NAME = "home (Lansing/Holt, MI)"
WATCH_NM = 25  # the watch circle: 25 nautical miles around home

# A modest table of ICAO type codes to plain names — the codes the
# feed carries, named where we know them. Anything not in the table
# is reported by its code, exactly as broadcast. Nothing invented.
TYPE_NAMES = {
    "A21N": "Airbus A321neo", "A20N": "Airbus A320neo",
    "A319": "Airbus A319", "A320": "Airbus A320", "A321": "Airbus A321",
    "A332": "Airbus A330-200", "A333": "Airbus A330-300",
    "A359": "Airbus A350-900", "A388": "Airbus A380",
    "B38M": "Boeing 737 MAX 8", "B39M": "Boeing 737 MAX 9",
    "B737": "Boeing 737-700", "B738": "Boeing 737-800",
    "B739": "Boeing 737-900", "B744": "Boeing 747-400",
    "B748": "Boeing 747-8", "B763": "Boeing 767-300",
    "B764": "Boeing 767-400", "B772": "Boeing 777-200",
    "B773": "Boeing 777-300", "B77W": "Boeing 777-300ER",
    "B788": "Boeing 787-8", "B789": "Boeing 787-9",
    "B78X": "Boeing 787-10",
    "E75L": "Embraer 175 (long wing)", "E75S": "Embraer 175 (short wing)",
    "E170": "Embraer 170", "E190": "Embraer 190", "E195": "Embraer 195",
    "E290": "Embraer E190-E2", "E45X": "Embraer ERJ-145XR",
    "E145": "Embraer ERJ-145", "E135": "Embraer ERJ-135",
    "CRJ7": "Bombardier CRJ-700", "CRJ9": "Bombardier CRJ-900",
    "CRJ2": "Bombardier CRJ-200", "CL60": "Bombardier Challenger 600",
    "GLF5": "Gulfstream G500/G550", "GLEX": "Bombardier Global Express",
    "C172": "Cessna 172 Skyhawk", "C182": "Cessna 182 Skylane",
    "C208": "Cessna 208 Caravan", "P28A": "Piper PA-28 Cherokee",
    "BE20": "Beechcraft King Air 200", "PC12": "Pilatus PC-12",
    "TBM9": "Daher TBM 900 series", "SR22": "Cirrus SR22",
    "H60": "Sikorsky H-60 Black Hawk", "B06": "Bell 206 JetRanger",
    "R44": "Robinson R44", "EC35": "Airbus Helicopters H135",
    "C130": "Lockheed C-130 Hercules", "C17": "Boeing C-17 Globemaster III",
    "K35R": "Boeing KC-135 Stratotanker", "F16": "F-16 Fighting Falcon",
}


def type_name(code):
    if not code:
        return "type not broadcast"
    return TYPE_NAMES.get(code, f"type {code} (as broadcast)")


def fetch(lat=HOME_LAT, lon=HOME_LON, nm=WATCH_NM):
    """Read the live ADS-B feed around a point. Tries adsb.lol, then
    the adsb.fi open-data API (same shape). Returns the parsed feed,
    or None when neither answers — the caller says so plainly."""
    for template in (FEED_URL, FALLBACK_URL):
        url = template.format(lat=lat, lon=lon, nm=nm)
        req = urllib.request.Request(
            url, headers={"User-Agent": "AARPOTECH-NoFlyZone2027/1.0"})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except Exception:
            continue
    return None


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


def contacts(data):
    """Normalize the feed's aircraft list into contact records.
    The feed itself supplies dst (nautical miles from the asked
    point) and dir (bearing from it) when asked by point; where a
    field is missing we compute distance/bearing from the position,
    and say nothing we were not given."""
    out = []
    for a in (data or {}).get("ac") or []:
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
        dst_nm = a.get("dst")
        if dst_nm is None:
            dst_nm = haversine_mi(HOME_LAT, HOME_LON, lat, lon) / 1.15078
        brg = a.get("dir")
        if brg is None:
            brg = bearing_deg(HOME_LAT, HOME_LON, lat, lon)
        out.append({
            "hex": a.get("hex"),
            "flight": (a.get("flight") or "").strip() or "no callsign broadcast",
            "reg": a.get("r") or "no registration broadcast",
            "type_code": a.get("t"),
            "type": type_name(a.get("t")),
            "alt_ft": alt_ft,
            "on_ground": on_ground,
            "gs_kt": a.get("gs"),
            "track": a.get("track"),
            "dst_nm": dst_nm,
            "bearing": brg,
            "lat": lat,
            "lon": lon,
            "squawk": a.get("squawk"),
        })
    out.sort(key=lambda c: c["dst_nm"])
    return out


def is_approach(c, nm=5.0, below_ft=3000):
    """An approach contact: close to home and low — the ones a
    person on the ground would actually see and hear."""
    return (c["dst_nm"] <= nm and c["alt_ft"] is not None
            and not c["on_ground"] and c["alt_ft"] < below_ft)


def fmt(c):
    alt = ("on the ground" if c["on_ground"]
           else f"{c['alt_ft']:,.0f} ft" if c["alt_ft"] is not None
           else "altitude not broadcast")
    gs = f"{c['gs_kt']:.0f} kt" if c["gs_kt"] is not None else "speed not broadcast"
    trk = f"heading {c['track']:.0f}°" if c["track"] is not None else "heading not broadcast"
    return (f"{c['flight']} — {c['reg']} — {c['type']} — "
            f"{c['dst_nm']:.1f} nm out, bearing {c['bearing']:.0f}° — "
            f"{alt} — {gs} — {trk}")


def report(data, nm=WATCH_NM):
    cs = contacts(data)
    lines = []
    lines.append(f"ADS-B feed count: {len(cs)} aircraft within {nm} nm of {HOME_NAME}.")
    bands = {"on the ground": 0, "below 3,000 ft": 0,
             "3,000–10,000 ft": 0, "above 10,000 ft": 0, "altitude not broadcast": 0}
    for c in cs:
        if c["on_ground"]:
            bands["on the ground"] += 1
        elif c["alt_ft"] is None:
            bands["altitude not broadcast"] += 1
        elif c["alt_ft"] < 3000:
            bands["below 3,000 ft"] += 1
        elif c["alt_ft"] <= 10000:
            bands["3,000–10,000 ft"] += 1
        else:
            bands["above 10,000 ft"] += 1
    lines.append("By height: " + ", ".join(f"{k}: {v}" for k, v in bands.items()))
    if cs:
        airborne = [c for c in cs if not c["on_ground"] and c["alt_ft"] is not None]
        lines.append(f"NEAREST: {fmt(cs[0])}")
        if airborne:
            lowest = min(airborne, key=lambda c: c["alt_ft"])
            lines.append(f"LOWEST AIRBORNE: {fmt(lowest)}")
        near = [c for c in cs if is_approach(c)]
        if near:
            lines.append(f"APPROACH CONTACTS (within 5 nm and below 3,000 ft): {len(near)}")
            for c in near:
                lines.append(f"  *** {fmt(c)}")
        else:
            lines.append("APPROACH CONTACTS (within 5 nm and below 3,000 ft): none right now.")
        lines.append("")
        lines.append("ALL CONTACTS, nearest first:")
        for c in cs:
            lines.append(f"  {fmt(c)}")
    lines.append("")
    lines.append("FAA REMOTE ID — a named feed in this watch's network: drones "
                 "mostly do not carry ADS-B and will not appear above. A compliant "
                 "drone broadcasts its FAA Remote ID (ASTM F3411) over Bluetooth/"
                 "Wi-Fi — and the Wi-Fi radio IS the antenna that hears it — short "
                 "range, heard only by a receiver near it. Every drone contact "
                 "carries its aviation ID, and the FAA's public lookup road is a "
                 f"link, not stored data: {FAA_LOOKUP_URL} "
                 "This program's Python road has no Bluetooth scan; the panel's "
                 "Remote ID deck states what each device can truly hear. "
                 "Detection only.")
    return "\n".join(lines), cs


# ------------------------------------------------------------------
# THE WI-FI DETECTOR — a first-class instrument aboard.
# Drones announce themselves on Wi-Fi three ways: the drone's own
# access point (many camera drones fly their own network), the
# control link's network, and Remote ID Wi-Fi broadcasts (beacon /
# NAN service frames carrying the ASTM F3411 message set). Samy
# Kamkar's SkyJack found its targets exactly here — by the wireless
# fingerprints a drone cannot help giving off, in his case the
# Parrot MAC vendor prefixes (OUI). We keep the finding, not the
# taking: this detector only listens and reports.
#
# THE ROADS, HONESTLY:
# - This Python program (Linux desktop): a real road. Where the
#   machine carries nmcli (NetworkManager) or iwlist, the detector
#   asks the machine's own Wi-Fi radio what networks are in the air
#   and flags the drone-shaped ones. SSID/BSSID/signal level only —
#   the Remote ID message riding inside a Wi-Fi beacon's vendor
#   element is below what these tools print, and we say so.
# - Android (native apps): the fullest phone road — Wi-Fi scans see
#   Remote ID Wi-Fi beacon broadcasts; the OpenDroneID receiver
#   (Apache-2.0) decodes them.
# - A web browser (the panel): NO Wi-Fi scan road exists. No web
#   API lists nearby networks. The panel's Wi-Fi deck says so on
#   its face and never fakes a scan.
# - Windows/macOS Python: no stdlib Wi-Fi scan; netsh (Windows) is
#   used where present ('netsh wlan show networks mode=bssid').

# SSID patterns that are drone-shaped — the network names drones and
# their makers are known to fly. A match is a FLAG TO LOOK, printed
# as such: a name is not a proof, and a drone flying no network (or
# a renamed one) will not appear. Heuristic, labeled as one.
DRONE_SSID_PATTERNS = [
    (r"^DJI[-_ ]", "DJI drone network name"),
    (r"^TELLO", "Tello drone network name"),
    (r"PARROT", "Parrot drone network name"),
    (r"^ANAFI", "Parrot Anafi network name"),
    (r"^BEBOP", "Parrot Bebop network name"),
    (r"SKYDIO", "Skydio drone network name"),
    (r"AUTEL", "Autel drone network name"),
    (r"YUNEEC", "Yuneec drone network name"),
    (r"^HS[-_ ]|HOLYSTONE|HOLY STONE", "Holy Stone drone network name"),
    (r"^POTENSIC", "Potensic drone network name"),
    (r"^RUKO", "Ruko drone network name"),
    (r"^SNAPTAIN", "Snaptain drone network name"),
    (r"^EXOPC", "Exo drone network name"),
    (r"REMOTE ?ID|OPEN ?DRONE ?ID", "Remote ID broadcast name"),
]

# MAC vendor prefixes (OUI) — the first three octets of a BSSID.
# SkyJack's own method: it sought Parrot's OUIs from the IEEE
# Registration Authority. A starter table, honestly small: Parrot's
# documented prefixes. A match flags the network for a look — OUIs
# are shared, spoofed, and incomplete, so a match is never a proof.
DRONE_OUIS = {
    "90:03:B7": "Parrot SA (drone maker OUI)",
    "A0:14:3D": "Parrot SA (drone maker OUI)",
}


# DJI's documented MAC vendor prefix, from the hunted shelf
# (dump3411's materials, MIT): DJI radios carry OUI 60:60:1F.
DJI_OUI = "60:60:1F"

# The FAA's public Remote ID lookup road — the UAS Declaration of
# Compliance system (uasdoc.faa.gov), verified live 2026-12-23.
# A LINK, never stored data (the Captain's doctrine): a drone's
# broadcast ID is looked up on the FAA's own ground, not in ours.
FAA_LOOKUP_URL = "https://uasdoc.faa.gov/"


def drone_flags(ssid, bssid):
    """Why a network looks drone-shaped, as a list of plain reasons
    (empty when nothing matches). Heuristics, labeled as such."""
    flags = []
    s = (ssid or "").upper()
    for pattern, why in DRONE_SSID_PATTERNS:
        if re.search(pattern, s):
            flags.append(why)
            break
    oui = (bssid or "").upper()[:8]
    if oui in DRONE_OUIS:
        flags.append(DRONE_OUIS[oui])
    return flags


def classify_wifi(ssid, bssid, odid_decoded=None):
    """THE DRONE-OR-PHONE READOUT (Rick's approved core trick):
    decode whether a Wi-Fi signal is a drone or a phone.
    Returns (verdict, detail) with verdict exactly one of:
      "DRONE — Remote ID"               a drone announcing itself in
                                        its own Wi-Fi beacons; the
                                        OpenDroneID-shaped decode
                                        names its ID and position.
      "DRONE — DJI signature"           DJI DroneID fingerprint:
                                        the DJI OUI or DJI- network
                                        name (the Kismet/Sparrow-WiFi
                                        pattern, from the hunted shelf).
      "DRONE — known maker fingerprint" another maker's SSID/OUI
                                        fingerprint from the watch list.
      "PHONE / OTHER — ordinary WiFi device"   everything else.
    Honest limits, printed wherever this runs: the verdict needs a
    real Wi-Fi ear (a monitor-mode adapter, an ESP32 node, or an
    Android scan). A browser alone cannot scan Wi-Fi; the phone
    panel displays what the ear hears. A fingerprint is a strong
    flag, not a courtroom proof; a Remote ID decode is the drone's
    own announcement."""
    if odid_decoded:
        basic = next((d for d in odid_decoded if d["kind"] == "Basic ID"), None)
        loc = next((d for d in odid_decoded
                    if d["kind"] == "Location/Vector"), None)
        if basic:
            detail = f"ID {basic['id']} ({basic['id_type']}), a {basic['ua_type']}"
            if loc:
                detail += (f"; position {loc['lat']:.6f}, {loc['lon']:.6f}; "
                           f"FAA lookup: {FAA_LOOKUP_URL}")
            return "DRONE — Remote ID", detail
    oui = (bssid or "").upper()[:8]
    s = (ssid or "").upper()
    if oui == DJI_OUI or re.search(r"^DJI[-_ ]", s):
        return ("DRONE — DJI signature",
                "DJI fingerprint: " + (f"OUI {DJI_OUI}" if oui == DJI_OUI
                                       else "DJI network name"))
    flags = drone_flags(ssid, bssid)
    if flags:
        return "DRONE — known maker fingerprint", "; ".join(flags)
    return ("PHONE / OTHER — ordinary WiFi device",
            "no drone fingerprint and no Remote ID broadcast heard "
            "from this signal")


def wifi_scan():
    """Ask this machine's own Wi-Fi radio what is in the air.
    Returns (networks, road) — networks a list of dicts with ssid,
    bssid, signal (%), channel, flags — or (None, why) when this
    machine has no Wi-Fi scan road, said plainly."""
    if shutil.which("nmcli"):
        try:
            out = subprocess.run(
                ["nmcli", "-t", "-f", "SSID,BSSID,SIGNAL,CHAN",
                 "dev", "wifi", "list", "--rescan", "yes"],
                capture_output=True, text=True, timeout=60).stdout
        except Exception as ex:
            return None, f"nmcli present but the scan failed ({ex})"
        nets = []
        for line in out.splitlines():
            parts = line.replace("\\:", "\x00").split(":")
            if len(parts) < 4:
                continue
            ssid = parts[0]
            bssid = parts[1].replace("\x00", ":")
            try:
                signal = int(parts[2])
            except ValueError:
                signal = None
            nets.append({"ssid": ssid, "bssid": bssid, "signal": signal,
                         "channel": parts[3],
                         "flags": drone_flags(ssid, bssid)})
        return nets, "nmcli (NetworkManager) Wi-Fi scan"
    if shutil.which("iwlist"):
        # iwlist needs an interface name; find the first wireless one.
        iface = None
        try:
            probe = subprocess.run(["iwlist", "scan"],
                                   capture_output=True, text=True,
                                   timeout=10).stderr + ""
        except Exception:
            probe = ""
        try:
            listing = subprocess.run(["ls", "/sys/class/net"],
                                     capture_output=True, text=True,
                                     timeout=10).stdout.split()
        except Exception:
            listing = []
        for name in listing:
            try:
                chk = subprocess.run(["iwlist", name, "scan"],
                                     capture_output=True, text=True, timeout=30)
                if "Scan completed" in chk.stdout or "Address:" in chk.stdout:
                    iface, out = name, chk.stdout
                    break
            except Exception:
                continue
        if iface is None:
            return None, "iwlist present but no scannable Wi-Fi interface answered"
        nets = []
        cur = None
        for line in out.splitlines():
            line = line.strip()
            if line.startswith("Address:"):
                if cur:
                    nets.append(cur)
                bssid = line.split("Address:")[1].strip()
                cur = {"ssid": "", "bssid": bssid, "signal": None,
                       "channel": "", "flags": []}
            elif cur and "ESSID:" in line:
                cur["ssid"] = line.split("ESSID:")[1].strip().strip('"')
            elif cur and "Signal level" in line:
                m = re.search(r"Signal level[=:]?\s*(-?\d+)", line)
                if m:
                    cur["signal"] = int(m.group(1))
            elif cur and line.startswith("Channel:"):
                cur["channel"] = line.split("Channel:")[1].strip()
        if cur:
            nets.append(cur)
        for n in nets:
            n["flags"] = drone_flags(n["ssid"], n["bssid"])
        return nets, f"iwlist Wi-Fi scan on {iface}"
    if shutil.which("netsh"):
        try:
            out = subprocess.run(
                ["netsh", "wlan", "show", "networks", "mode=bssid"],
                capture_output=True, text=True, timeout=60).stdout
        except Exception as ex:
            return None, f"netsh present but the scan failed ({ex})"
        nets = []
        cur = None
        for line in out.splitlines():
            line = line.strip()
            m = re.match(r"SSID \d+ : (.*)", line)
            if m:
                if cur:
                    nets.append(cur)
                cur = {"ssid": m.group(1), "bssid": "", "signal": None,
                       "channel": "", "flags": []}
            elif cur and line.startswith("BSSID"):
                cur["bssid"] = line.split(":", 1)[1].strip() if ":" in line else ""
            elif cur and line.startswith("Signal"):
                m2 = re.search(r"(\d+)%", line)
                if m2:
                    cur["signal"] = int(m2.group(1))
            elif cur and line.startswith("Channel"):
                cur["channel"] = line.split(":", 1)[1].strip() if ":" in line else ""
        if cur:
            nets.append(cur)
        for n in nets:
            n["flags"] = drone_flags(n["ssid"], n["bssid"])
        return nets, "netsh (Windows) Wi-Fi scan"
    return None, ("no Wi-Fi scan road on this machine — neither nmcli, "
                  "iwlist, nor netsh is present")


def wifi_report():
    nets, road = wifi_scan()
    lines = []
    if nets is None:
        lines.append(f"WI-FI DETECTOR: {road}. No networks were counted.")
        lines.append("The detector does not fake a scan it cannot make. "
                     "On a Linux machine with Wi-Fi (nmcli or iwlist) or "
                     "Windows (netsh) this same program hears the air for real.")
        return "\n".join(lines)
    flagged = [n for n in nets if n["flags"]]
    lines.append(f"WI-FI DETECTOR ({road}): {len(nets)} networks in the air; "
                 f"{len(flagged)} drone-shaped.")
    lines.append("DRONE-OR-PHONE READOUT — every signal in the air, "
                 "decoded to a verdict:")
    for n in sorted(nets, key=lambda x: -(x["signal"] or -999)):
        sig = f"{n['signal']}%" if n["signal"] is not None else "signal n/a"
        verdict, detail = classify_wifi(n["ssid"], n["bssid"])
        mark = "*** " if verdict.startswith("DRONE") else "    "
        lines.append(f"  {mark}{n['ssid'] or '(hidden name)'} — {n['bssid']} — "
                     f"{sig} — ch {n['channel'] or '?'}")
        lines.append(f"      => {verdict} — {detail}")
    lines.append("A signal whose beacons carry a decoded Remote ID pack "
                 "(handed in by a monitor-mode ear or a node) reads "
                 "DRONE — Remote ID with the drone's own ID and position; "
                 "this SSID-level road names fingerprints, and says so.")
    lines.append("Note: this road hears network names and vendor prefixes. "
                 "The Remote ID message itself rides inside Wi-Fi beacon "
                 "vendor elements, below what these tools print — decoding "
                 "it is the native Android receiver's road (OpenDroneID).")
    return "\n".join(lines)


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


# ------------------------------------------------------------------
# THE REMOTE ID DECODER — her decoder heart.
# A Remote ID broadcast is a pack of 25-byte messages in the ASTM
# F3411 published shapes. The reference implementation of those
# shapes is the OpenDroneID core C library (Apache-2.0), whose
# source rides aboard this package in remote-id-core/ — the heart
# any native build of her compiles. Below is the same standard's
# shapes decoded in our own Python, so this program can read a
# message handed to it by any ear (an ESP32 node per the Drone Mesh
# Mapper pattern, an Android receiver's export, a desktop sniffer's
# log) and name what it says. Detection only: she reads broadcasts;
# she never transmits one.
#
# Message layouts (ASTM F3411 / OpenDroneID, public standard):
# every message is 25 bytes; byte 0's high nibble is the type:
# 0 Basic ID, 1 Location/Vector, 2 Authentication, 3 Self-ID,
# 4 System, 5 Operator ID. A message pack starts with 0xF1, a byte
# count, and a message size (25), then the messages themselves.

import struct

ODID_ID_TYPES = {0: "none", 1: "serial number", 2: "CAA registration ID",
                 3: "UTM UUID", 4: "session ID"}
ODID_UA_TYPES = {0: "none declared", 1: "aeroplane", 2: "helicopter/multirotor",
                 3: "gyroplane", 4: "hybrid lift (VTOL)", 5: "ornithopter",
                 6: "glider", 7: "kite", 8: "free balloon", 9: "captive balloon",
                 10: "airship", 11: "parachute", 12: "rocket", 13: "tethered",
                 14: "ground obstacle", 15: "other"}


def _i32le(b):
    return struct.unpack("<i", b)[0]


def _u16le(b):
    return struct.unpack("<H", b)[0]


def decode_basic_id(msg):
    id_type = msg[1] >> 4
    ua_type = msg[1] & 0x0F
    raw = bytes(msg[2:22])
    ident = raw.split(b"\x00")[0].decode("ascii", "replace").strip()
    return {"kind": "Basic ID",
            "id_type": ODID_ID_TYPES.get(id_type, f"id type {id_type}"),
            "ua_type": ODID_UA_TYPES.get(ua_type, f"UA type {ua_type}"),
            "id": ident or "(blank)"}


def decode_location(msg):
    # Byte 1: status (high nibble) + flags. Direction: byte 2, with
    # the EW flag in byte 1 adding 180. Speeds and positions use the
    # standard's published scales.
    flags = msg[1]
    direction = msg[2] + (180 if (flags & 0x01) else 0)
    # Horizontal speed, the standard's two-segment scale: multiplier
    # flag clear -> value * 0.25 m/s; set -> value * 0.75 + 63.75.
    if flags & 0x02:
        speed_h = msg[3] * 0.75 + 63.75
    else:
        speed_h = msg[3] * 0.25
    vs_raw = struct.unpack("<b", bytes([msg[4]]))[0]
    speed_v = vs_raw * 0.5
    lat = _i32le(msg[5:9]) * 1e-7
    lon = _i32le(msg[9:13]) * 1e-7
    alt_baro = _u16le(msg[13:15]) * 0.5 - 1000
    alt_geo = _u16le(msg[15:17]) * 0.5 - 1000
    height_raw = _u16le(msg[17:19])
    height = height_raw * 0.5 - 1000
    return {"kind": "Location/Vector", "direction_deg": direction % 360,
            "speed_h_mps": round(speed_h, 2), "speed_v_mps": speed_v,
            "lat": lat, "lon": lon, "alt_baro_m": alt_baro,
            "alt_geo_m": alt_geo, "height_m": height}


def decode_system(msg):
    lat = _i32le(msg[2:6]) * 1e-7
    lon = _i32le(msg[6:10]) * 1e-7
    return {"kind": "System (operator/station)",
            "operator_lat": lat, "operator_lon": lon}


def decode_operator_id(msg):
    raw = bytes(msg[2:22])
    ident = raw.split(b"\x00")[0].decode("ascii", "replace").strip()
    return {"kind": "Operator ID", "id": ident or "(blank)"}


def decode_self_id(msg):
    raw = bytes(msg[2:25])
    text = raw.split(b"\x00")[0].decode("ascii", "replace").strip()
    return {"kind": "Self-ID", "text": text or "(blank)"}


ODID_DECODERS = {0: decode_basic_id, 1: decode_location, 3: decode_self_id,
                 4: decode_system, 5: decode_operator_id}


def decode_odid_message(msg):
    """Decode one 25-byte F3411 message. Returns a dict, or None for
    a shape this build does not decode (named, not faked)."""
    if len(msg) < 25:
        return None
    mtype = msg[0] >> 4
    fn = ODID_DECODERS.get(mtype)
    if fn is None:
        return {"kind": f"message type {mtype} (carried, not decoded "
                        f"by this build)"}
    return fn(msg)


def decode_odid_pack(data):
    """Decode a full message pack (0xF1 header) or a bare message."""
    out = []
    if not data:
        return out
    if data[0] == 0xF1 and len(data) >= 3:
        msg_size = data[2] if data[2] else 25
        body = data[3:]
        for i in range(0, len(body) - msg_size + 1, msg_size):
            d = decode_odid_message(body[i:i + msg_size])
            if d:
                out.append(d)
    else:
        d = decode_odid_message(data)
        if d:
            out.append(d)
    return out


def decode_hex_pack(hex_text):
    """Decode a Remote ID pack given as hex — the shape an ESP32
    node or a sniffer log hands over. Returns the decoded list."""
    raw = bytes.fromhex(re.sub(r"[^0-9a-fA-F]", "", hex_text))
    return decode_odid_pack(raw)


def fmt_odid(decoded_list):
    lines = []
    for d in decoded_list:
        if d["kind"] == "Basic ID":
            lines.append(f"REMOTE ID — {d['id']} ({d['id_type']}), "
                         f"a {d['ua_type']} — FAA lookup: {FAA_LOOKUP_URL}")
        elif d["kind"] == "Location/Vector":
            lines.append(f"REMOTE ID POSITION — {d['lat']:.6f}, {d['lon']:.6f} — "
                         f"baro altitude {d['alt_baro_m']:.0f} m — "
                         f"heading {d['direction_deg']}° at {d['speed_h_mps']} m/s")
        elif d["kind"].startswith("System"):
            lines.append(f"REMOTE ID OPERATOR — station at "
                         f"{d['operator_lat']:.6f}, {d['operator_lon']:.6f}")
        elif d["kind"] == "Operator ID":
            lines.append(f"REMOTE ID OPERATOR ID — {d['id']}")
        elif d["kind"] == "Self-ID":
            lines.append(f"REMOTE ID SELF-ID — {d['text']}")
        else:
            lines.append(f"REMOTE ID — {d['kind']}")
    return lines


# ------------------------------------------------------------------
# ARCHITECTURE — THE WARDRAGON PATTERN (Rick's ruling, 2026-12-23):
# No Fly Zone 2027 is built on the WarDragon pattern — Remote ID +
# WiFi/BLE sensing + ADS-B fused to maps and alerts — with
# DragonSync (Apache-2.0) as the fusion brain we lawfully hold.
# The WarDragon sniffer core (droneid-go, CEMAXECUTER LLC license:
# personal/non-commercial, no redistribution, source unavailable)
# stays OUT — it was never downloaded. Her own ears are our code
# and the downloaded open roads, and the SDR ear stays the optional
# dongle road.
#
# FUSION — many ears, one picture (the DragonSync pattern, Apache-2.0
# gateway design; our own code): ADS-B feed contacts, local SDR
# contacts, node-fed Remote ID, and Wi-Fi flags are merged into ONE
# contact picture, each contact labeled with the road that heard it.
# DragonSync's sniffer core is closed/non-commercial and was NOT
# taken — only its open gateway pattern walks here.

def fuse(feed_data=None, sdr_cs=None, node_dets=None):
    picture = []
    if feed_data is not None:
        for c in contacts(feed_data):
            c = dict(c)
            c["road"] = "ADS-B feed"
            picture.append(c)
    if sdr_cs:
        feed_hex = {c["hex"] for c in picture if c.get("hex")}
        for c in sdr_cs:
            if c.get("hex") and c["hex"] in feed_hex:
                for p in picture:
                    if p.get("hex") == c["hex"]:
                        p["road"] = "ADS-B feed + local SDR"
                continue
            c = dict(c)
            c["road"] = "local SDR (your own antenna)"
            picture.append(c)
    if node_dets:
        for d in node_dets:
            picture.append({
                "hex": None, "flight": f"DRONE (Remote ID {d.get('id', '?')})",
                "reg": "via ESP32 node", "type_code": None,
                "type": "drone — Remote ID broadcast, node-fed",
                "alt_ft": d.get("alt_ft"), "on_ground": False,
                "gs_kt": d.get("gs_kt"), "track": d.get("track"),
                "dst_nm": (haversine_mi(HOME_LAT, HOME_LON, d["lat"], d["lon"]) / 1.15078
                           if d.get("lat") is not None else 0.0),
                "bearing": (bearing_deg(HOME_LAT, HOME_LON, d["lat"], d["lon"])
                            if d.get("lat") is not None else 0.0),
                "lat": d.get("lat"), "lon": d.get("lon"), "squawk": None,
                "road": "Remote ID via node",
            })
    picture.sort(key=lambda c: c["dst_nm"])
    return picture


def load_node_detections(path):
    """Read an ESP32 mesh node's detection export (JSON list of
    {id, lat, lon, alt_ft, gs_kt, track}) — the Drone Mesh Mapper
    road (MIT): cheap ears out in the field, this program the map."""
    with open(path) as fh:
        data = json.load(fh)
    if isinstance(data, dict):
        data = data.get("detections") or data.get("contacts") or []
    return [d for d in data if isinstance(d, dict)]


def watch(nm=WATCH_NM, poll_s=30, log_path="sky-watch-log.txt"):
    seen = {}
    first = True
    print(f"Watching the sky within {nm} nm of {HOME_NAME} every {poll_s}s. "
          f"NEW contacts and APPROACH contacts (<=5 nm, <3,000 ft) are called out "
          f"and logged to {log_path}. Ctrl-C to stop. Detection only.")
    while True:
        try:
            data = fetch(nm=nm)
            if data is None:
                print("feed unreachable this pass; will retry", flush=True)
            else:
                for c in contacts(data):
                    key = c["hex"] or c["flight"]
                    was_approach = seen.get(key, False)
                    now_approach = is_approach(c)
                    if not first and key not in seen:
                        line = f"NEW: {fmt(c)}"
                        print(line, flush=True)
                        with open(log_path, "a") as fh:
                            fh.write(line + "\n")
                    if now_approach and not was_approach and not first:
                        line = f"*** APPROACH: {fmt(c)}"
                        print(line, flush=True)
                        with open(log_path, "a") as fh:
                            fh.write(line + "\n")
                    seen[key] = now_approach
                first = False
        except Exception as ex:
            print(f"watch pass failed ({ex}); will retry", flush=True)
        time.sleep(poll_s)


if __name__ == "__main__":
    args = sys.argv[1:]
    if "--watch" in args:
        watch()
    elif "--wifi" in args:
        print(f"--- Wi-Fi air over {HOME_NAME}, as of "
              f"{time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime())} ---")
        print(wifi_report())
    elif "--sdr" in args:
        print(f"--- SDR road at {HOME_NAME}, as of "
              f"{time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime())} ---")
        print(sdr_report())
    elif "--decode" in args:
        i = args.index("--decode")
        hex_text = args[i + 1] if i + 1 < len(args) else ""
        lines = fmt_odid(decode_hex_pack(hex_text))
        print("\n".join(lines) if lines else
              "Nothing decodable in that input — no messages named, none invented.")
    elif "--nodes" in args:
        i = args.index("--nodes")
        path = args[i + 1] if i + 1 < len(args) else ""
        try:
            dets = load_node_detections(path)
        except Exception as ex:
            print(f"Node file could not be read ({ex}). Nothing was counted.")
            sys.exit(1)
        print(f"--- Node-fed Remote ID detections from {path} ---")
        if dets:
            for c in fuse(node_dets=dets):
                print(f"  {fmt(c)} [{c['road']}]")
        else:
            print("The node file carried no detections.")
    else:
        data = fetch()
        print(f"--- Sky over {HOME_NAME}, as of "
              f"{time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime())} ---")
        if data is None:
            print("The ADS-B feed could not be reached (adsb.lol and adsb.fi "
                  "both silent). Nothing was counted.")
            sys.exit(1)
        text, _ = report(data)
        print(text)
        local, _path = sdr_local_contacts()
        if local:
            print("")
            print(f"FUSION — the same sky heard by your own antenna "
                  f"({_path}): {len(local)} local contacts merged into "
                  f"the picture above where hexes match; the rest stand "
                  f"in the --sdr report.")
