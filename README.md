# crc-voice-dside

A voice-driven "virtual D-side" for [VATSIM CRC](https://docs.virtualnas.net/crc/overview/) ERAM.
Hold a push-to-talk key, speak a clearance, and get the matching ERAM MCA command.

> **Status:** early prototype. The phrase-to-command parser works and is tested.
> Audio capture, speech-to-text, and CRC input injection are not built yet.

## How it works

```
PTT hotkey -> mic capture -> speech-to-text -> parser -> callsign resolver
           -> command generator -> confirm overlay -> keystrokes into CRC's MCA
```

Always keep a human confirm step. It catches misrecognitions (similar callsigns,
altitudes) before they reach the system and keeps this a controller aid, not an autonomous agent.

## Try the parser

```bash
pip install -e ".[dev]"
pytest
python -c "from crc_voice import parse_utterance as p; print(p('american one two three climb and maintain flight level three five zero'))"
# QZ 350 AAL123
```

## Repo layout

| Path | Purpose |
|---|---|
| `commands/eram_commands.yaml` | Data-driven table of CRC ERAM commands (source: vNAS docs). Fix syntax here. |
| `src/crc_voice/parser.py` | Rule-based phraseology to ERAM command |
| `src/crc_voice/callsigns.py` | Telephony to ICAO mapping (TODO: VATSIM data feed matching) |
| `tests/fixtures/phrases.yaml` | Spoken phrase to expected command. **Contribute cases here.** |

## Currently supported phrases

Assigned altitude (QZ), interim altitude (QQ), heading and speed (QS), direct-to (QU),
handoff, on-frequency (`//`), drop track (QX), flight plan readout (QF).

## Roadmap

1. [x] Parser MVP with test fixtures
2. [ ] Push-to-talk capture with configurable hotkey (settings menu)
3. [ ] Local speech-to-text (whisper.cpp / faster-whisper) biased to aviation vocabulary
4. [ ] Callsign matching against the live VATSIM data feed
5. [ ] Confirm overlay and keystroke injection into CRC (SendInput on Windows)
6. [ ] More commands: QT, DM, QB, QP, AM, route amendments
7. [ ] Desktop app and installer (C# / .NET is the likely target)

## Before you rely on it

CRC has no public plugin API, so input is simulated keystrokes. Check with your facility
staff and VATSIM support that input-automation tools are acceptable for your use.

## License

MIT
