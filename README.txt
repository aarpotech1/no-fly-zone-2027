NO FLY ZONE 2027 — by Captain Rick
Captain Rick's drone detector. An AARPOTECH program.

"Captain Rick's drone detector — the only one in the world."
Portable — $59 straight. Shared with the world.
(She joins the fleet's price line: the Tricorder at $19.99,
the Ghost Detector at $2.99, No Fly Zone 2027 at $59 straight.)

Her cover: the Captain on the bridge of the SS Doober, Earth in the
window — "the Captain looking out the spaceship's window while the
ship scans for drones." (Captain Rick's own caption.)

WHAT SHE IS
A sky watch that stands ALONE: her own folder, her own package, her
own screen. She is not a deck or an option inside any other program.
(A Tricorder add-on edition of her also exists — a separate plug-in
piece that stands BESIDE Captain Rick's Personal Tricorder, the way
Stan Talks to Ghost stands beside the Ghost Detector. She never
becomes part of the Tricorder.)

Her architecture is the WARDRAGON PATTERN: many ears fused into one
picture — scope, contacts, alerts. The fusion brain is DragonSync
(Apache-2.0), the part of the WarDragon stack we lawfully hold. The
WarDragon sniffer core is closed and non-commercial; it is not
aboard, and was never downloaded. Her ears are our own code and the
open roads below.

THE LAW OF THIS BUILD — DETECTION ONLY
She detects, names, and reports aircraft. She never intercepts,
jams, spoofs, takes over, or touches another aircraft. She only
listens to what aircraft broadcast about themselves in the open.

HER ROADS — AND WHAT EACH DEVICE TRULY HEARS
- ADS-B FEED (real, everywhere): airliners and manned aircraft,
  read live from the free adsb.lol open-data feed (ODbL 1.0;
  adsb.fi is the fallback). Off a dongle's own antenna, ADS-B
  carries 100+ miles — the longest ear she has.
- REMOTE ID (the drone's own voice): a compliant drone broadcasts
  ASTM F3411 — ID, position, height, speed, pilot's station — over
  Bluetooth and Wi-Fi. Short by design: phone-class ears hear it at
  hundreds of meters. Her decoder heart is the OpenDroneID core C
  library (Apache-2.0), aboard in remote-id-core/; her Python
  program decodes the same standard's messages in our own code
  (python3 no_fly_zone_2027.py --decode <hex pack>), from any ear
  that hands her one.
- WI-FI DETECTOR (first-class instrument): watches the air's
  networks for the drone-shaped ones — drone access points, maker
  names, and vendor prefixes (the fingerprint Samy Kamkar's work
  taught the world to look for). Real scans: her Python program on
  Linux (nmcli/iwlist) and Windows (netsh); native Android hears
  the Wi-Fi Remote ID beacons themselves. NO web browser can scan
  Wi-Fi — her panel says so on its face and never fakes one.
- SDR EARS (OPTIONAL — never required): an RTL-SDR class dongle on
  a desktop widens her hearing (dump1090 pulls 1090 MHz ADS-B off
  your own antenna). She runs her full watch without it; where one
  is plugged in, the face says so. No dead panel for anyone without
  a dongle. Run: python3 no_fly_zone_2027.py --sdr

THE DONGLE ATTACHMENT — FREE WITH THE PROGRAM
Her package carries a dongle/ folder: the dongle ATTACHMENT —
the SDR-ear road/code (dongle/dongle_ears.py, the same road as
--sdr, runnable on its own) with its own note
(dongle/README-DONGLE.txt). The deal, plain:

    The attachment is free with the program.
    The dongle hardware itself you buy from third-party
    sources — we don't sell the hardware.

That's the whole deal: the attachment rides in the full package
at no charge; the radio hardware it drives is bought elsewhere.
AARPOTECH sells no hardware.
- NODE EARS: cheap ESP32 receiver nodes (the Drone Mesh Mapper
  pattern, MIT) hear Remote ID out in the field and relay it in;
  her Python fuses their detections into the one picture:
  python3 no_fly_zone_2027.py --nodes node-export.json
- CAMERA SENSE: the one sense that sees a drone broadcasting
  nothing (the mainship pattern, Apache-2.0) — a native/desktop
  road, named aboard; the panel does not pretend to run it.
- THE PHONE PANEL truly runs: the scope, the contacts, the alerts,
  Stan, the session log, and internet-fed ADS-B. In a browser it
  cannot itself scan Wi-Fi or Bluetooth (iPhone: no door at all;
  Chrome offers a Bluetooth LE scan road on some builds, and where
  it exists her Remote ID deck truly listens). The desktop/dongle
  road runs the heavy ears. All of this is stated on her face.

STAN ABOARD
Stan's brain rides in her — a copy of stanley-brain.js merged ONE
WAY from the Stan 1000 master (SHA-256 verified at build time).
The watch thinks and answers with Stan's mind, in his voice; he is
her lead spokesman, serial 001. His learning folder does NOT
travel — only the brain copy merges in, exactly as the Captain
ordered. The DEMO edition carries no brain (house rule).

RUNNING HER
- Panel: open no-fly-zone-2027-panel.html in any modern browser
  (keep stanley-brain.js, the cover, and the icons beside it).
- Python (stdlib only, Windows/Linux/macOS):
    python3 no_fly_zone_2027.py            the sky report, live
    python3 no_fly_zone_2027.py --watch    watch mode + sky log
    python3 no_fly_zone_2027.py --wifi     the Wi-Fi detector
    python3 no_fly_zone_2027.py --sdr      the dongle road report
    python3 no_fly_zone_2027.py --decode <hex>   decode a Remote ID pack
    python3 no_fly_zone_2027.py --nodes <file>   fuse node detections
- Her own diagnostic: python3 diagnostic.py
- Rebuild the packages: python3 build_package.py

HOME GROUND
The watch measures from Lansing/Holt, MI (42.6915, -84.5484) —
Captain Rick's ground.

UPDATES & STABILITY (fleet standard)
The owner chooses AUTOMATIC or MANUAL updates for his programs.
A bad download or update is caught by her in-house diagnostic, and
she restores herself from her last good package — the zips this
build produces are her restore points.

Built at Captain Rick's word, December 23, 2026.
AARPOTECH (est. 2002), Lansing, Michigan.
Licensed under the AARPOTECH Attribution License — see LICENSE.txt.
Credits for everything borrowed, hunted, or patterned — CREDITS.txt.

----------------------------------------------------------------
FINE PRINT
----------------------------------------------------------------
        ******************************************
        *      AARPOTECH · SEAL OF INTEGRITY      *
        ******************************************
        True words in the papers. Honest counts
        on the bench. Nothing forced on anybody.

Everything we sell is a program that we package.

FCC NOTICE — RECEIVE-ONLY SOFTWARE. This program is software only. It contains no radio transmitter and no radio receiver, it emits no radio-frequency energy, and it is not a radio frequency device under 47 CFR 2.801 or 47 CFR Part 15; no FCC equipment authorization is required for this software, none is held for it, and AARPOTECH claims no FCC certification, approval, or endorsement for it. The program reads data published for the public (such as USGS and NASA feeds) and plays, by link, the streams that licensed stations publish for the public, over your own device's internet connection; the stations — not this program — hold the FCC licenses for their transmissions. Any radio hardware you use with this program (your telephone, or a receiver or antenna you supply) is the equipment of its own manufacturer, which is responsible for that hardware's compliance with Part 15 of the FCC Rules; the maker of this software is not the manufacturer of your hardware. Operation of any radio frequency device is subject to the condition that it must not cause harmful interference (47 CFR 15.5). This software is not designed or marketed to receive cellular telephone frequencies, and it must not be used to intercept private communications (47 CFR 15.9 and 15.121; 18 U.S.C. 2511; 47 U.S.C. 605).

If you use this software with a scanning receiver or software-defined receiver that you supply, that hardware must comply with 47 CFR 15.121: it must be incapable of tuning, or of being readily altered to tune, the cellular radiotelephone bands, and modifying a receiver to receive cellular transmissions voids its certification under 47 CFR 15.121(d). Third-party antennas and receivers are your own equipment, installed at your own risk.


THE CAPTAIN'S COMPILED NOTES
----------------------------
The Captain's own notes for this build — compiled and edited
from the note papers in this folder — stand in COMPILED-NOTES.txt,
distributed with her papers under the house Notes Law
(December 23, 2026).

=====================================================================
TESTERS WANTED — NO FLY ZONE 2027
=====================================================================
The Captain is asking for testers, and for design help, to bring
her up to par.

What to test: the radar sweep; the Remote ID decode; the dongle roads — detection only, as she is built.

How to report: open an Issue on her GitHub repo and say what you
pressed, what happened, and your device and browser. Design help
is welcome by the same road.

THE CAPTAIN'S PROMISE: testers and design helpers whose work lands
in the build will be mentioned in the final build for their
attributes — your name in her credits, for what you gave.

