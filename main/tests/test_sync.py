"""Shared library files must match the boilerplate."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sync_shared import check_shared  # noqa: E402


class TestSharedSync(unittest.TestCase):
    def test_libraries_match_boilerplate_shared_files(self):
        self.assertEqual(check_shared(), [])


if __name__ == "__main__":
    unittest.main()
