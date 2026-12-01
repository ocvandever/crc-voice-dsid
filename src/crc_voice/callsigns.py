"""Callsign resolution.

MVP: telephony designator -> ICAO code, plus spoken digits.
TODO: fuzzy-match against the live VATSIM data feed so only aircraft that
actually exist can resolve, weighted toward traffic in your sector.
"""

TELEPHONY = {
    "american": "AAL", "delta": "DAL", "united": "UAL", "southwest": "SWA",
    "jetblue": "JBU", "speedbird": "BAW", "lufthansa": "DLH", "air canada": "ACA",
    "alaska": "ASA", "spirit": "NKS", "frontier": "FFT", "skywest": "SKW",
    "envoy": "ENY", "cactus": "AWE", "air france": "AFR", "westjet": "WJA",
    "fedex": "FDX", "ups": "UPS", "republic": "RPA", "endeavor": "EDV",
}


def match_telephony(text: str):
    """Return (icao, rest_of_text) if text starts with a known telephony, else None."""
    for name in sorted(TELEPHONY, key=len, reverse=True):
        if text == name or text.startswith(name + " "):
            return TELEPHONY[name], text[len(name):].strip()
    return None
