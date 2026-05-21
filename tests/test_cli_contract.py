import os
import subprocess
import sys
import unittest
from pathlib import Path

from app.app import require_gemini_api_key


ROOT = Path(__file__).resolve().parents[1]


class CliContractTest(unittest.TestCase):
    def test_missing_key_fails_before_genkit_import(self) -> None:
        env = {
            key: value
            for key, value in os.environ.items()
            if key not in {"GEMINI_API_KEY", "GENKIT_ENV"}
        }
        result = subprocess.run(
            [sys.executable, str(ROOT / "main.py")],
            cwd=ROOT,
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )

        self.assertEqual(result.returncode, 64)
        self.assertEqual(result.stdout, "")
        self.assertEqual(
            result.stderr,
            "Set GEMINI_API_KEY before running the sample flow.\n",
        )

    def test_key_requirement_is_explicit(self) -> None:
        with self.assertRaisesRegex(RuntimeError, "Set GEMINI_API_KEY"):
            require_gemini_api_key({})

        self.assertEqual(require_gemini_api_key({"GEMINI_API_KEY": " key "}), "key")


if __name__ == "__main__":
    unittest.main()
