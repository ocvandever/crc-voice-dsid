"""Rule-based phraseology -> ERAM command parser.

Input is STT text such as "american one two three climb and maintain flight
level three five zero". Output is a structured Command that renders to the MCA
string "QZ 350 AAL123".

Syntax reference: https://docs.virtualnas.net/crc/eram/ (see commands/eram_commands.yaml)
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from .callsigns import match_telephony
from .numbers import squash_digits, words_to_digits


@dataclass
class Command:
    action: str
    flid: str
    args: dict = field(default_factory=dict)
    mca: str = ""

    def __str__(self) -> str:
        return self.mca


def _resolve_callsign(text: str):
    """Return (callsign, remaining_text) or None."""
    m = match_telephony(text)
    if m:
        icao, rest = m
        toks = rest.split()
        # callsigns are digits only here; stop at first non-digit token
        digits = []
        i = 0
        while i < len(toks) and toks[i].isdigit():
            digits.append(toks[i])
            i += 1
        if not digits:
            return None
        return icao + "".join(digits), " ".join(toks[i:])
    return None


def _norm(text: str) -> str:
    text = re.sub(r"[,.]", " ", text.lower())
    text = " ".join(text.split())
    return squash_digits(words_to_digits(text))


def parse_utterance(text: str) -> Command | None:
    t = _norm(text)
    cs = _resolve_callsign(t)
    if not cs:
        return None
    flid, rest = cs

    # On frequency: "radar contact" / "on frequency"
    if re.search(r"\b(on frequency|radar contact|checked in)\b", rest):
        return Command("on_frequency", flid, {}, f"//{flid}")

    # Handoff: "handoff to sector 12" / "contact center ... " keep to explicit handoff
    m = re.search(r"\bhand ?off(?: to)?(?: sector)? (\w+)\b", rest)
    if m:
        sector = m.group(1).upper()
        return Command("handoff", flid, {"sector": sector}, f"{sector} {flid}")

    # Drop track
    if re.search(r"\b(drop track|radar service terminated)\b", rest):
        return Command("drop_track", flid, {}, f"QX {flid}")

    # Flight plan readout
    if re.search(r"\b(read (?:the )?flight plan|flight plan readout)\b", rest):
        return Command("flight_plan_readout", flid, {}, f"QF {flid}")

    # Direct to fix
    m = re.search(r"\b(?:proceed )?direct(?: to)? ([a-z]{3,5})\b", rest)
    if m:
        fix = m.group(1).upper()
        return Command("direct_to", flid, {"fix": fix}, f"QU {fix} {flid}")

    # Heading
    m = re.search(r"\bheading (\d{3})\b", rest)
    if m:
        hdg = m.group(1)
        return Command("heading", flid, {"heading": hdg}, f"QS {hdg} {flid}")

    # Speed
    m = re.search(r"\b(\d{3})\s*(?:knots|kts)\b", rest) or re.search(r"\bspeed (\d{3})\b", rest)
    if m:
        spd = m.group(1)
        return Command("speed", flid, {"speed": spd}, f"QS /{spd} {flid}")

    # Altitude (interim if "interim"/"temporary"; else assigned)
    alt = None
    m = re.search(r"\bflight level (\d{3})\b", rest)
    if m:
        alt = m.group(1)
    else:
        m = re.search(r"\b(\d{1,2}) thousand(?: (\d) hundred)?\b", rest) or \
            re.search(r"\b(\d{1,2}) thousand\b", rest)
        if m:
            thousands = int(m.group(1))
            hundreds = int(m.group(2)) if m.lastindex and m.lastindex >= 2 and m.group(2) else 0
            alt = f"{thousands * 10 + hundreds:03d}"
    if alt and re.search(r"\b(climb|descend|maintain|altitude|flight level)\b", rest):
        if re.search(r"\b(interim|temporary)\b", rest):
            return Command("interim_altitude", flid, {"altitude": alt}, f"QQ {alt} {flid}")
        return Command("assigned_altitude", flid, {"altitude": alt}, f"QZ {alt} {flid}")

    return None
