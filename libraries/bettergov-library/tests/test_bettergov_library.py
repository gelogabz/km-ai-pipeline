"""End-to-end checks for the BetterGov library two-gate flow."""

import hashlib
import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

POC_ROOT = Path(__file__).resolve().parents[1]
RUNS_DIR = POC_ROOT / "runs"
CONTENT_DIR = POC_ROOT / "content"
SITE_DIR = POC_ROOT / "site"


def run(*args):
    return subprocess.run(
        [sys.executable, "pipeline/flow.py", *args],
        cwd=POC_ROOT,
        capture_output=True,
        text=True,
    )


def load(path):
    return json.loads((POC_ROOT / path).read_text(encoding="utf-8"))


def discover(query):
    before = set(RUNS_DIR.iterdir()) if RUNS_DIR.exists() else set()
    proc = run("discover", "--query", query)
    if proc.returncode != 0:
        raise RuntimeError(f"discover failed:\n{proc.stdout}\n{proc.stderr}")
    new_runs = (set(RUNS_DIR.iterdir()) if RUNS_DIR.exists() else set()) - before
    if len(new_runs) != 1:
        raise RuntimeError(f"expected one new run, got {new_runs}")
    return next(iter(new_runs))


def tree_hash(root):
    if not root.exists():
        return None
    digest = hashlib.sha256()
    for path in sorted(p for p in root.rglob("*") if p.is_file()):
        digest.update(str(path.relative_to(root)).encode())
        digest.update(path.read_bytes())
    return digest.hexdigest()


def _backup_library(cls):
    import shutil
    import tempfile

    tmp = tempfile.TemporaryDirectory()
    root = Path(tmp.name)
    dirs = ("runs", "content", "site")
    files = ("data/published.json", "data/published-vault.jsonl", "data/vault.jsonl", "data/guides.json", "data/source-map.json")
    review_log = POC_ROOT.parents[1] / "contexts" / "review-log.md"
    review_log_backup = root / "review-log.md"
    if review_log.exists():
        shutil.copy2(review_log, review_log_backup)
    for rel in dirs:
        source = POC_ROOT / rel
        if source.exists():
            shutil.copytree(source, root / rel)
    for rel in files:
        source = POC_ROOT / rel
        if source.exists():
            target = root / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, target)

    def restore():
        for rel in dirs:
            source = root / rel
            target = POC_ROOT / rel
            if target.exists():
                shutil.rmtree(target)
            if source.exists():
                shutil.copytree(source, target)
        for rel in files:
            source = root / rel
            if source.exists():
                target = POC_ROOT / rel
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source, target)
        if review_log.exists() and review_log_backup.exists():
            shutil.copy2(review_log_backup, review_log)
        elif review_log.exists() and not review_log_backup.exists():
            review_log.unlink()
        tmp.cleanup()

    cls.addClassCleanup(restore)


class TestPoc2Flow(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _backup_library(cls)
        ingest = run("ingest")
        if ingest.returncode != 0:
            raise RuntimeError(f"ingest failed:\n{ingest.stdout}\n{ingest.stderr}")

        with (POC_ROOT / "data" / "vault.jsonl").open(encoding="utf-8") as handle:
            cls.vault = [json.loads(line) for line in handle if line.strip()]
        cls.source_map = load("data/source-map.json")

        # Gate 1 rejection: no drafts generated, library/site unchanged.
        cls.rejected_run = discover("marriage")
        cls.content_before_report_reject = tree_hash(CONTENT_DIR)
        cls.site_before_report_reject = tree_hash(SITE_DIR)
        reject_report = run(
            "report", "reject", cls.rejected_run.name, "--note", "Not relevant for this run."
        )
        if reject_report.returncode != 0:
            raise RuntimeError(reject_report.stderr)
        cls.content_after_report_reject = tree_hash(CONTENT_DIR)
        cls.site_after_report_reject = tree_hash(SITE_DIR)

        # Happy path: Gate 1 -> drafts + Gate 2 report -> Gate 2 -> published MD + site + bot.
        cls.main_run = discover("passport")
        cls.report = load(cls.main_run / "report.json")
        cls.main_run_had_draft_before_approval = (cls.main_run / "draft").exists()
        cls.main_run_had_report_md_before_approval = (cls.main_run / "draft-report.md").exists()
        approve_report = run("report", "approve", cls.main_run.name, "--note", "Scope approved.")
        if approve_report.returncode != 0:
            raise RuntimeError(approve_report.stderr)
        cls.draft_report = load(cls.main_run / "draft-report.json")
        cls.draft_report_md = (cls.main_run / "draft-report.md").read_text(encoding="utf-8")
        cls.manifest = load(cls.main_run / "draft" / "manifest.json")
        cls.draft_material = (cls.main_run / "draft" / "instructional-material" / "index.md").read_text(encoding="utf-8")
        cls.draft_path = (cls.main_run / "draft" / "learning-path" / "index.md").read_text(encoding="utf-8")
        cls.draft_quiz = (cls.main_run / "draft" / "quiz" / "index.md").read_text(encoding="utf-8")
        cls.content_before_gate2 = tree_hash(CONTENT_DIR)
        cls.site_before_gate2 = tree_hash(SITE_DIR)
        cls.main_run_content_before_gate2 = (CONTENT_DIR / "updates" / cls.main_run.name).exists()

        approve_products = run(
            "products", "approve", cls.main_run.name, "--note", "Draft report approved."
        )
        if approve_products.returncode != 0:
            raise RuntimeError(approve_products.stderr)
        cls.published_manifest = load("data/published.json")
        cls.site_index = (SITE_DIR / "index.html").read_text(encoding="utf-8")
        cls.site_page_html = {
            product: (SITE_DIR / "updates" / cls.main_run.name / product / "index.html").read_text(encoding="utf-8")
            for product in ("instructional-material", "learning-path", "quiz")
        }

        # Gate 2 rejection: drafts exist, nothing published, site unchanged.
        cls.products_rejected_run = discover("dti")
        approve_second_report = run("report", "approve", cls.products_rejected_run.name)
        if approve_second_report.returncode != 0:
            raise RuntimeError(approve_second_report.stderr)
        cls.site_before_products_reject = tree_hash(SITE_DIR)
        cls.content_before_products_reject = tree_hash(CONTENT_DIR)
        reject_products = run(
            "products", "reject", cls.products_rejected_run.name, "--note", "Needs a rewrite."
        )
        if reject_products.returncode != 0:
            raise RuntimeError(reject_products.stderr)
        cls.site_after_products_reject = tree_hash(SITE_DIR)
        cls.content_after_products_reject = tree_hash(CONTENT_DIR)

    def test_vault_is_normalized_and_unique(self):
        self.assertGreater(len(self.vault), 1000)
        ids = [item["id"] for item in self.vault]
        self.assertEqual(len(ids), len(set(ids)))
        for item in self.vault:
            for field in ("id", "kind", "title", "text", "url", "source", "meta"):
                self.assertIn(field, item)
            self.assertTrue(item["title"])
        counts = self.source_map["counts_by_kind"]
        self.assertEqual(counts["guide"], 19)
        self.assertEqual(counts["service"], 190)
        self.assertEqual(counts["agency"], 490)
        self.assertEqual(counts["office"], 320)
        self.assertEqual(sum(counts.values()), len(self.vault))
        self.assertNotIn("lesson", counts)

    def test_discover_stops_at_gate_1_report(self):
        self.assertEqual(self.report["status"], "awaiting_report_review")
        self.assertIsNone(self.report["decision"])
        self.assertTrue(self.report["trigger"]["title"])
        self.assertTrue(self.report["trigger"]["url"].startswith("https://bettergov.ph/"))
        self.assertGreaterEqual(len(self.report["related_terms"]), 2)
        self.assertGreaterEqual(len(self.report["alternatives"]), 1)
        products = self.report["proposed_products"]
        self.assertEqual(set(products), {"instructional_material", "learning_path", "quiz"})
        self.assertNotIn("existing_lessons", self.report)
        self.assertIn("Custom lesson sequence", products["learning_path"]["format"])
        self.assertIn("writing_plan", self.report)
        self.assertIn("writing-guide.md", self.report["writing_plan"]["guides"]["writing_guide"]["path"])
        self.assertIn("ux-outline.md", self.report["writing_plan"]["guides"]["ux_outline"]["path"])
        report_md = (self.main_run / "report.md").read_text(encoding="utf-8")
        self.assertIn("## Human gate 1", report_md)
        self.assertNotIn("gelogabz.github.io/marketplaceglossary", report_md)
        self.assertFalse(self.main_run_had_report_md_before_approval)
        self.assertFalse(self.main_run_had_draft_before_approval)

    def test_report_reject_stops_before_drafting(self):
        run_state = load(self.rejected_run / "run.json")
        report = load(self.rejected_run / "report.json")
        self.assertEqual(run_state["status"], "report_rejected")
        self.assertEqual(run_state["gate_1_report"]["decision"], "rejected")
        self.assertEqual(report["decision"]["decision"], "rejected")
        self.assertEqual(report["writing_plan"]["content_type"], "How-to guide")
        self.assertFalse((self.rejected_run / "draft").exists())
        self.assertFalse((self.rejected_run / "draft-report.md").exists())
        self.assertEqual(self.content_before_report_reject, self.content_after_report_reject)
        self.assertEqual(self.site_before_report_reject, self.site_after_report_reject)

    def test_gate_1_approval_generates_drafts_and_gate_2_report(self):
        run_state = load(self.main_run / "run.json")
        self.assertEqual(run_state["gate_1_report"]["decision"], "approved")
        events = [(event["stage"], event["action"]) for event in run_state["history"]]
        self.assertIn(("gate_1_report", "approved"), events)
        self.assertIn(("drafting", "drafts_generated"), events)
        self.assertTrue(self.draft_material.startswith("# "))
        self.assertTrue(self.draft_path.startswith("# Learning path"))
        self.assertTrue(self.draft_quiz.startswith("# Knowledge check"))
        self.assertIn("## What you'll be able to do", self.draft_material)
        self.assertIn("## What this guide covers", self.draft_material)
        self.assertIn("## At a glance", self.draft_material)
        self.assertIn("## What this means for", self.draft_material)
        self.assertIn("## Key services and agencies", self.draft_material)
        self.assertIn("## Try it", self.draft_material)
        self.assertIn("**Category:** Travel & ID", self.draft_material)
        self.assertNotIn("**Relevancy:**", self.draft_material)
        self.assertNotIn("●", self.draft_material)
        self.assertIn("## What you'll be able to do", self.draft_path)
        self.assertIn("## Steps", self.draft_path)
        self.assertIn("### 2. Prepare before you start", self.draft_path)
        self.assertIn("### 3. Steps 1–", self.draft_path)
        self.assertIn("Apply it to your work", self.draft_path)
        self.assertIn("**Pause and check.**", self.draft_path)
        self.assertIn("**Your task.**", self.draft_path)
        self.assertNotIn("Existing LMS lessons", self.draft_path)
        self.assertNotIn("Connect to existing lessons", self.draft_material)
        self.assertIn("/glossary/", self.draft_path)
        self.assertIn("/glossary/", self.draft_material)
        self.assertIn("/glossary/", self.draft_quiz)
        self.assertNotIn("gelogabz.github.io/marketplaceglossary", self.draft_material + self.draft_path + self.draft_quiz)
        self.assertIn("## Answers and feedback", self.draft_quiz)
        self.assertGreaterEqual(len(self.draft_quiz.split("### Question ")) - 1, 5)
        self.assertGreaterEqual(len(self.manifest["objectives"]), 3)
        self.assertTrue(self.manifest["persona_action"])
        self.assertEqual(self.manifest["alignment"]["learning_path"]["kind"], "custom-lesson-sequence")
        self.assertFalse(self.main_run_content_before_gate2)

    def test_gate_2_report_has_samples_checklist_and_alignment(self):
        self.assertEqual(self.draft_report["status"], "awaiting_products_review")
        self.assertTrue(self.draft_report_md.startswith("# Draft review report"))
        self.assertIn("## Draft samples", self.draft_report_md)
        self.assertIn("## Review checklist", self.draft_report_md)
        self.assertIn("## Alignment", self.draft_report_md)
        self.assertIn("## Human gate 2", self.draft_report_md)
        self.assertIn("static-site-gen", self.draft_report_md)
        self.assertTrue(self.draft_report["samples"]["instructional_material_lead"])
        self.assertEqual(self.draft_report["samples"]["quiz_questions"], 5)
        self.assertTrue(self.draft_report["samples"]["quiz_sample"]["prompt"])
        self.assertTrue(self.draft_report["samples"]["objectives"])
        self.assertTrue(self.draft_report["samples"]["practice_task"])
        checklist = {row["item"]: row["status"] for row in self.draft_report["checklist"]}
        self.assertEqual(checklist["Source URL and reviewed date present"], "pass")
        self.assertEqual(checklist["Learning objectives visible and measurable"], "pass")
        self.assertEqual(checklist["Persona-specific action included"], "pass")
        self.assertEqual(checklist["Practice or transfer task included"], "pass")
        self.assertEqual(checklist["Quiz mixes question types"], "pass")
        self.assertEqual(checklist["Quiz includes explanatory feedback"], "pass")
        self.assertEqual(checklist["Learning path concepts grounded in the guide"], "pass")
        self.assertEqual(checklist["Learning path is generated for this topic, not reused from a fixed course"], "pass")
        self.assertEqual(checklist["Learning path includes objectives, practice, and step checks"], "pass")
        self.assertEqual(checklist["Glossary links point to local glossary pages"], "pass")
        self.assertEqual(checklist["Evaluation plan covers L1/L2 and L3 where required"], "pass")
        self.assertEqual(checklist["Markdown renders through static-site-gen parser"], "pass")
        self.assertEqual(len(self.manifest["quiz_answers"]), 5)
        self.assertEqual(self.manifest["guides"], self.report["writing_plan"]["guides"])

    def test_quiz_mixes_types_and_includes_feedback(self):
        types = [trace["type"] for trace in self.manifest["alignment"]["quiz_traces"]]
        self.assertEqual(types.count("SINGLE_CHOICE"), 4)
        self.assertEqual(types.count("ORDERING"), 1)
        for answer in self.manifest["quiz_answers"]:
            self.assertTrue(answer["explanation"])
            self.assertIn(answer["objective_id"], {"obj1", "obj2"})
        ordering = next(answer for answer in self.manifest["quiz_answers"] if answer["type"] == "ORDERING")
        self.assertEqual(len(ordering["answer"]), 4)
        for question_id in ("q1", "q2", "q3", "q4"):
            answer = next(item for item in self.manifest["quiz_answers"] if item["question"] == question_id)
            self.assertIn(answer["answer_index"], range(4))
        self.assertNotIn("Which concept matches this description?", self.draft_quiz)

    def test_gate_2_approval_publishes_markdown_site_and_bot_index(self):
        run_state = load(self.main_run / "run.json")
        self.assertEqual(run_state["status"], "published")
        self.assertEqual(run_state["gate_2_products"]["decision"], "approved")
        for product in ("instructional-material", "learning-path", "quiz"):
            content = CONTENT_DIR / "updates" / self.main_run.name / product / "index.md"
            self.assertTrue(content.exists())
            html = self.site_page_html[product]
            self.assertIn("<h1>", html)
            self.assertIn("site.css", html)
        self.assertIn(self.main_run.name, self.site_index)
        self.assertIn("Instructional material", self.site_index)
        self.assertIn("Knowledge check", self.site_index)
        self.assertTrue((SITE_DIR / "site.css").exists())
        self.assertTrue((SITE_DIR / "chat.js").exists())
        self.assertTrue((SITE_DIR / "chat.css").exists())
        self.assertTrue((CONTENT_DIR / "glossary" / "index.md").exists())
        self.assertTrue((SITE_DIR / "glossary" / "index.html").exists())
        self.assertIn('href="glossary/"', self.site_index)
        concept = self.manifest["alignment"]["path_terms"][0]
        concept_slug = re.sub(r"[^a-z0-9]+", "-", concept["slug"].lower()).strip("-")
        concept_page = SITE_DIR / "glossary" / concept_slug / "index.html"
        self.assertTrue(concept_page.exists(), concept_page)
        concept_html = concept_page.read_text(encoding="utf-8")
        self.assertIn("Definition", concept_html)
        self.assertIn("Used in", concept_html)
        self.assertNotIn("gelogabz.github.io/marketplaceglossary", concept_html)
        for html in [self.site_index, *self.site_page_html.values()]:
            self.assertIn('id="chat-toggle"', html)
            self.assertIn('chat.js', html)
        self.assertIn('href="updates/', self.site_index)
        published_ids = [entry["run_id"] for entry in self.published_manifest["runs"]]
        self.assertIn(self.main_run.name, published_ids)
        source_dates = [entry["source_update"]["date"] for entry in self.published_manifest["runs"]]
        self.assertEqual(source_dates, sorted(source_dates, reverse=True))
        review_log = POC_ROOT.parents[1] / "contexts" / "review-log.md"
        if review_log.exists():
            log_text = review_log.read_text(encoding="utf-8")
            self.assertIn(self.main_run.name, log_text)
            self.assertIn(self.report["trigger"]["url"], log_text)
        vault_lines = (POC_ROOT / "data" / "published-vault.jsonl").read_text(encoding="utf-8").splitlines()
        units = [json.loads(line) for line in vault_lines if line.strip()]
        self.assertTrue(units)
        self.assertTrue(any(unit["meta"]["run_id"] == self.main_run.name for unit in units))
        self.assertTrue(any(unit["kind"] == "published-instructional-material" for unit in units))
        self.assertTrue(any(unit["kind"] == "published-learning-path" for unit in units))
        self.assertFalse(any(unit["kind"] == "published-quiz" for unit in units))

    def test_products_reject_keeps_site_and_library_unchanged(self):
        run_state = load(self.products_rejected_run / "run.json")
        self.assertEqual(run_state["status"], "products_rejected")
        self.assertEqual(run_state["gate_2_products"]["decision"], "rejected")
        self.assertTrue((self.products_rejected_run / "draft-report.md").exists())
        self.assertTrue((self.products_rejected_run / "draft").exists())
        self.assertFalse((CONTENT_DIR / "updates" / self.products_rejected_run.name).exists())
        self.assertEqual(self.site_before_products_reject, self.site_after_products_reject)
        self.assertEqual(self.content_before_products_reject, self.content_after_products_reject)

    def test_gates_cannot_be_skipped(self):
        blocked = run("products", "approve", self.rejected_run.name)
        self.assertNotEqual(blocked.returncode, 0)
        self.assertIn("not awaiting_products_review", blocked.stderr)
        blocked_report = run("report", "approve", self.main_run.name)
        self.assertNotEqual(blocked_report.returncode, 0)
        self.assertIn("not awaiting_report_review", blocked_report.stderr)

    def test_web_server_serves_site_and_local_chat_api(self):
        import threading
        import urllib.error
        import urllib.request

        sys.path.insert(0, str(POC_ROOT / "bot"))
        import web

        server = web.create_server("127.0.0.1", 0)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            base = f"http://127.0.0.1:{server.server_address[1]}"
            with urllib.request.urlopen(base + "/") as response:
                html = response.read().decode("utf-8")
            self.assertIn('id="chat-toggle"', html)
            with urllib.request.urlopen(base + "/chat.js") as response:
                self.assertEqual(response.status, 200)
            with self.assertRaises(urllib.error.HTTPError) as missing:
                urllib.request.urlopen(base + "/update-does-not-exist")
            self.assertEqual(missing.exception.code, 404)
            missing.exception.close()

            with urllib.request.urlopen(base + "/api/config") as response:
                config = json.loads(response.read())
            self.assertIn(config["provider"], ("ollama", "openrouter", "ollama+openrouter", "none"))
            self.assertIn("models", config)
            self.assertIn("documents", config)
            request = urllib.request.Request(
                base + "/api/ask",
                data=json.dumps({"question": ""}).encode(),
                headers={"Content-Type": "application/json"},
            )
            with urllib.request.urlopen(request) as response:
                events = [json.loads(line) for line in response.read().decode().splitlines() if line.strip()]
            self.assertEqual(events[0]["error"], "Ask a question first.")
            self.assertTrue(events[-1]["done"])
        finally:
            server.shutdown()
            server.server_close()

    def test_bot_retrieves_published_product_and_base_vault(self):
        proc = subprocess.run(
            [
                sys.executable, "bot/main.py",
                "How do I get a Philippine passport?",
                "--offline", "-k", "5",
            ],
            cwd=POC_ROOT, capture_output=True, text=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("/updates/", proc.stdout)
        self.assertNotIn("Correct answer", proc.stdout)
        proc = subprocess.run(
            [sys.executable, "bot/main.py", "NBI clearance", "--offline", "-k", "3"],
            cwd=POC_ROOT, capture_output=True, text=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("NBI", proc.stdout)


if __name__ == "__main__":
    unittest.main()
