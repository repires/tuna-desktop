#!/usr/bin/env python3
"""Test scripts/tuna-toplevel-drag-proof runs and validates xdg_toplevel_drag_v1 protocol.

This test exercises the toplevel-drag protocol from a real client (protocol-probe)
and verifies the drag start, motion, and drop/cancel paths are exercised.
"""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
PROOF = ROOT / "scripts/tuna-toplevel-drag-proof"
REQUIRED_ASSERTIONS = [
    "S-READY",
    "S-DRAGGING",
    "S-DROP-CANCEL",
    "S-DROPPED",
    "S-FINAL-POS",
]


class TestToplevelDragProof(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.artifacts = Path(self.temporary.name) / "artifacts"
        self.artifacts.mkdir(parents=True)
        # Set custom artifacts dir via env so proof writes there
        self.env = os.environ.copy()
        self.env["TUNA_ARTIFACTS"] = str(self.artifacts)

    def tearDown(self):
        self.temporary.cleanup()

    def test_proof_runs_and_produces_assertions(self):
        """Run the proof script via tuna-proof-session and verify it exits successfully with expected assertions."""
        # Create a minimal state file for the proof to use
        state_file = self.artifacts / "compositor-state.json"
        state_file.write_text('{"layers": [], "windows": []}')

        result = subprocess.run(
            ["scripts/lib/tuna-proof-session", "--bus", "--", str(PROOF), "--state", str(state_file)],
            capture_output=True,
            text=True,
            timeout=120,
            env=self.env,
        )

        self.assertEqual(
            result.returncode, 0,
            f"Proof script exited with {result.returncode}. stdout:\n{result.stdout}\nstderr:\n{result.stderr}"
        )

        # Verify assertions.txt was created
        assertions_file = self.artifacts / "assertions.txt"
        self.assertTrue(
            assertions_file.exists(),
            f"assertions.txt not found at {assertions_file}"
        )

        assertions = assertions_file.read_text()
        print(f"Assertions content:\n{assertions}")

        # Verify all required assertions are present
        for assertion in REQUIRED_ASSERTIONS:
            self.assertIn(
                f"{assertion} pass",
                assertions,
                f"Missing required assertion: {assertion} pass\nActual assertions:\n{assertions}"
            )

        # Verify no failures
        self.assertNotIn(
            "fail",
            assertions,
            f"Assertions contain failures:\n{assertions}"
        )

        # Verify no panics in nested log
        nested_log = self.artifacts / "nested.log"
        if nested_log.exists():
            log_content = nested_log.read_text()
            self.assertNotIn(
                "panicked",
                log_content,
                f"Panic found in nested.log:\n{log_content}"
            )

    def test_proof_help_works(self):
        """Verify proof script --help works."""
        result = subprocess.run(
            ["scripts/lib/tuna-proof-session", "--bus", "--", str(PROOF), "--help"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertEqual(result.returncode, 0)
        self.assertIn("tuna-toplevel-drag-proof", result.stdout)


if __name__ == "__main__":
    unittest.main()
