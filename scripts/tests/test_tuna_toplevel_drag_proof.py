#!/usr/bin/env python3
"""Source checks only; the protocol-probe binary is a CI build artefact."""
from pathlib import Path
import unittest
ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / 'scripts' / 'tuna-toplevel-drag-proof'


class Contract(unittest.TestCase):
    def test_script_exists_and_is_executable(self):
        self.assertTrue(SCRIPT.is_file(), SCRIPT)
        self.assertTrue(SCRIPT.stat().st_mode & 0o111, 'not executable')

    def test_gate_id_protocol_probe_invocation(self):
        body = SCRIPT.read_text()
        self.assertIn('G-TOPLEVEL-DRAG', body)
        self.assertIn('protocol-probe toplevel-drag', body)
        self.assertIn('--state "$CSTATE"', body)

    def test_missing_binary_fails_with_no_protocol_probe(self):
        body = SCRIPT.read_text()
        self.assertIn('NO-PROTOCOL-PROBE', body)
        self.assertIn('[[ -x "$COMPANIONS/protocol-probe" ]]', body)

    def test_gates_ready_dragging_dropped(self):
        body = SCRIPT.read_text()
        self.assertIn('"ready"', body)
        self.assertIn('"dragging"', body)
        self.assertIn('"dropped"', body)

    def test_tab_attaches_at_offset_30_15(self):
        body = SCRIPT.read_text()
        # Pointer at (x,y): tab lands at (x-30, y-15) — drag.attach(&top, 30, 15)
        self.assertIn('drag_x - 30', body)
        self.assertIn('drag_y - 15', body)

    def test_final_release_position_670_435(self):
        body = SCRIPT.read_text()
        # jq --argjson px 670 --argjson py 435 and comparison .rect[0] == $px
        self.assertIn('--argjson px 670', body)
        self.assertIn('--argjson py 435', body)


if __name__ == '__main__':
    unittest.main()