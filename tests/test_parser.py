import pathlib
import unittest

import yaml

from crc_voice import parse_utterance

FIXTURES = pathlib.Path(__file__).parent / "fixtures" / "phrases.yaml"


class PhraseFixtures(unittest.TestCase):
    def test_all_fixtures(self):
        cases = yaml.safe_load(FIXTURES.read_text())
        for case in cases:
            with self.subTest(say=case["say"]):
                cmd = parse_utterance(case["say"])
                self.assertIsNotNone(cmd, f"no parse for: {case['say']}")
                self.assertEqual(cmd.mca, case["mca"])

    def test_unknown_callsign_returns_none(self):
        self.assertIsNone(parse_utterance("climb and maintain flight level three five zero"))


if __name__ == "__main__":
    unittest.main()
