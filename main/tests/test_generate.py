"""Checks that main/generate.py creates a working library."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

MAIN_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MAIN_ROOT))

from generate import generate_library  # noqa: E402


class TestGenerateLibrary(unittest.TestCase):
    def test_generates_and_runs_a_library(self):
        spec = MAIN_ROOT / "examples" / "sample-source.json"
        with tempfile.TemporaryDirectory() as tmp:
            target = generate_library(spec, libraries_root=tmp)
            self.assertEqual(target.name, "sample-library")
            for rel in (
                "source.json",
                "workspace.json",
                "README.md",
                "pipeline/flow.py",
                "pipeline/ingest.py",
                "sitegen/template.html",
                "tests/test_library.py",
                "scripts/refresh.py",
            ):
                self.assertTrue((target / rel).exists(), rel)
            self.assertTrue((target / "data" / "vault.jsonl").exists())
            workspace = json.loads((target / "workspace.json").read_text(encoding="utf-8"))
            self.assertEqual(workspace["name"], "sample")
            self.assertIn("barangay-clearance", workspace["topic_concepts"])
            readme = (target / "README.md").read_text(encoding="utf-8")
            template = (target / "sitegen" / "template.html").read_text(encoding="utf-8")
            self.assertNotIn("__LIBRARY_", readme + template)
            workflow = Path(tmp) / ".github" / "workflows" / "refresh-sample-library.yml"
            self.assertTrue(workflow.exists())
            workflow_text = workflow.read_text(encoding="utf-8")
            self.assertIn("cron:", workflow_text)
            self.assertIn("scripts/refresh.py", workflow_text)

            def run(*args):
                return subprocess.run(
                    [sys.executable, "pipeline/flow.py", *args],
                    cwd=target,
                    capture_output=True,
                    text=True,
                )

            proc = run("discover", "--guide", "barangay-clearance")
            self.assertEqual(proc.returncode, 0, proc.stderr)
            run_id = next(
                line.split()[1] for line in proc.stdout.splitlines() if line.startswith("run_id")
            )
            self.assertEqual(run("report", "approve", run_id).returncode, 0)
            proc = run("products", "approve", run_id)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertTrue((target / "site" / "index.html").exists())
            self.assertTrue((target / "site" / "glossary" / "index.html").exists())
            self.assertTrue(
                (target / "content" / "updates" / run_id / "learning-path" / "index.md").exists()
            )

    def test_refuses_existing_library(self):
        spec = MAIN_ROOT / "examples" / "sample-source.json"
        with tempfile.TemporaryDirectory() as tmp:
            generate_library(spec, libraries_root=tmp)
            with self.assertRaises(FileExistsError):
                generate_library(spec, libraries_root=tmp)


if __name__ == "__main__":
    unittest.main()
