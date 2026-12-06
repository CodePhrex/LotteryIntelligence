import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from jackpot_audit_cli import main


class JackpotAuditCliTests(unittest.TestCase):
    def test_exit_codes(self):
        with tempfile.TemporaryDirectory() as directory:
            archive = Path(directory) / "draws.csv"
            rules = Path(directory) / "rules.json"
            rules.write_text(json.dumps([dict(game="powerball", start="2020-01-01",
                end="2020-12-31", main_max=69, bonus_max=26, source="synthetic test")]))
            args = [str(archive), "--game", "powerball", "--rules", str(rules)]
            header = "game,draw_date,numbers,bonus\n"
            row = "powerball,2020-01-01,1 2 3 4 5,6\n"
            for body, expected in [(row, 0), (row + row, 1), ("", 1),
                                   (row.replace("2020-01-01", "2021-01-01"), 1)]:
                archive.write_text(header + body)
                output = io.StringIO()
                with contextlib.redirect_stdout(output):
                    self.assertEqual(main(args), expected)
                self.assertEqual(json.loads(output.getvalue())["game"], "powerball")
            rules.write_text("{}")
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(main(args), 2)


if __name__ == "__main__":
    unittest.main()
