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

sys.path.insert(0, str(MAIN_ROOT / "boilerplate" / "pipeline"))
import sourcegen  # noqa: E402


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
            self.assertIn("concurrency:", workflow_text)
            self.assertIn("workspace.json", workflow_text)
            self.assertIn("git pull --rebase origin main", workflow_text)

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
            material = (target / "content" / "updates" / run_id / "instructional-material" / "index.md").read_text(encoding="utf-8")
            self.assertNotIn("Relevancy", material)
            self.assertNotIn("●", material)
            site_js = (target / "sitegen" / "static" / "site.js").read_text(encoding="utf-8")
            self.assertIn("PAGE_SIZE = 10", site_js)

    def test_published_sorting_and_review_log_helpers(self):
        runs = [
            {"run_id": "old", "published_at": "2026-12-27T01:00:00+00:00", "source_update": {"date": "2026-09-28"}},
            {"run_id": "new", "published_at": "2026-12-27T02:00:00+00:00", "source_update": {"date": "2026-10-02"}},
            {"run_id": "same-day-later", "published_at": "2026-12-27T03:00:00+00:00", "source_update": {"date": "2026-09-28"}},
        ]
        ordered = sourcegen.sort_published_runs(runs)
        self.assertEqual([item["run_id"] for item in ordered], ["new", "same-day-later", "old"])
        with tempfile.TemporaryDirectory() as tmp:
            log = Path(tmp) / "review-log.md"
            log.write_text("# Review log\n\n| Date | Library | Run | Source | Source date | Changed | Reviewer |\n|---|---|---|---|---|---|---|\n", encoding="utf-8")
            entry = {
                "run_id": "2026-12-27-sample",
                "published_at": "2026-12-27T03:12:50+00:00",
                "source_update": {"title": "Sample | Topic", "url": "https://example.org/sample", "date": "2026-10-09"},
                "products": {"instructional-material": {}, "learning-path": {}, "quiz": {}},
            }
            self.assertTrue(sourcegen.append_review_log(log, entry, "sample-library", "Gelo Baring"))
            text = log.read_text(encoding="utf-8")
            self.assertIn("sample-library", text)
            self.assertIn("Sample \\| Topic", text)
            self.assertIn("https://example.org/sample", text)
            self.assertIn("Gelo Baring", text)

    def test_refuses_existing_library(self):
        spec = MAIN_ROOT / "examples" / "sample-source.json"
        with tempfile.TemporaryDirectory() as tmp:
            generate_library(spec, libraries_root=tmp)
            with self.assertRaises(FileExistsError):
                generate_library(spec, libraries_root=tmp)


if __name__ == "__main__":
    unittest.main()
