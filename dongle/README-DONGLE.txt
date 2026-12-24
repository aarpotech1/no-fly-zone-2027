THE DONGLE ATTACHMENT — NO FLY ZONE 2027, by Captain Rick
==========================================================

THE DEAL, PLAIN:

    The attachment is FREE with the program.
    The dongle hardware itself you buy from third-party
    sources — we don't sell the hardware.

That's the whole deal. This folder rides inside the program's
package at no charge. What it holds is the ATTACHMENT — the
SDR-ear road/code. The piece of radio hardware it drives is
yours to buy elsewhere; AARPOTECH sells no hardware.

WHAT'S IN THIS FOLDER
- dongle_ears.py — the attachment itself: the SDR/dongle road
  of No Fly Zone 2027, lifted whole out of the main program
  (the same code as `python3 no_fly_zone_2027.py --sdr`) so it
  runs on its own from this folder. Python standard library
  only — Windows, Linux, macOS.
- README-DONGLE.txt — this note.

WHAT THE ATTACHMENT DOES
Run it:  python3 dongle_ears.py

It reports, honestly, what the machine truly has:
- whether an RTL-SDR class dongle (RTL2832U + tuner — about
  $38–40 from third-party sellers) is plugged in;
- which SDR tools are aboard (rtl_test / rtl_433 / rtl_adsb /
  dump1090);
- and where dump1090 is already running, every aircraft your
  own antenna hears, read from dump1090's local aircraft file —
  real contacts off your own antenna, no network feed involved.
  Off a dongle's own antenna, ADS-B carries 100+ miles — the
  longest ear No Fly Zone 2027 has.

THE HONEST LIMITS
- The dongle ears are OPTIONAL, never required. No Fly Zone
  2027 runs her full watch without them; where one is plugged
  in, her hearing widens, and the face says so. No dead panel
  for anyone without a dongle.
- This attachment detects the dongle and its tools and reads a
  running dump1090's file. It does not start the radio itself.
- The common RTL-SDR dongle hears 1090 MHz ADS-B. The 2.4 GHz
  band where Remote ID and drone links live is a different,
  dearer radio — we claim only what the common dongle truly
  does.
- A web browser cannot drive a USB dongle; this is a desktop
  Python road. On Android the dongle road is a native-app road
  (USB-OTG), noted, not claimed here.

DETECTION ONLY — the law of the whole build: the attachment
detects, names, and reports aircraft. It never intercepts,
jams, takes over, or touches another aircraft.

Built at Captain Rick's word, December 23, 2026.
AARPOTECH (est. 2002), Lansing, Michigan.
Licensed under the AARPOTECH Attribution License — see
LICENSE.txt in the program's main folder.
