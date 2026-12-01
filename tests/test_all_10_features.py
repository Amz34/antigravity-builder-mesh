"""
Comprehensive E2E Automated Test Suite for Google Antigravity 10 Primitives
Validates 100% of the capabilities featured in Shubham Saboo's LinkedIn briefing.
"""
import unittest
import sys
import os
import shutil
import time
import json
import threading
import urllib.request
import urllib.error
from http.server import ThreadingHTTPServer

# Add features dir to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../src/features")))
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from swarm_runner import AntigravitySwarmEngine
from neon_hydrogen_orchestrator import NeonHydrogenOrchestrator
from teamwork_state_machine import TeamworkSession, MilestoneStatus
from marketplace_bundler import MarketplaceBundler, MarketplacePluginManifest
from workflow_runner import WorkflowEngine
from btw_sidecar import BtwSidecarEngine
from browser_tester import HeadlessBrowserTester
from goal_harness import GoalEngine
from learn_distiller import LearnRuleDistiller
from remote_control_mesh import RemoteControlMesh
from server import HubRequestHandler, _RATE_BUCKETS

class TestAntigravity10Primitives(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.test_scratch = os.path.abspath(os.path.join(os.path.dirname(__file__), "../scratch_test"))
        os.makedirs(cls.test_scratch, exist_ok=True)

    @classmethod
    def tearDownClass(cls):
        if os.path.exists(cls.test_scratch):
            shutil.rmtree(cls.test_scratch, ignore_errors=True)

    def test_01_swarm_partition_and_coordinator_gate(self):
        """Feature 1: /swarm splits task across workers and coordinator verifies."""
        engine = AntigravitySwarmEngine()
        receipt = engine.execute_swarm(
            main_task="Migrate auth subsystem",
            task_slices=[
                {"worker_id": "w1", "role": "DB Specialist", "task": "Migrate schema to PostgreSQL"},
                {"worker_id": "w2", "role": "Crypto Specialist", "task": "Implement Argon2 password hashing"}
            ]
        )
        self.assertTrue(receipt.success)
        self.assertEqual(receipt.coordinator_verdict, "APPROVED")
        self.assertEqual(len(receipt.worker_tasks), 2)
        self.assertTrue(all(w.status == "COMPLETED" for w in receipt.worker_tasks))

    def test_02_neon_planning_hydrogen_building(self):
        """Feature 2: Orchestrator lets Neon plan while Hydrogen builds."""
        orchestrator = NeonHydrogenOrchestrator()
        plan = orchestrator.plan("Build Redis-backed cache layer")
        self.assertEqual(plan.planner_model, "gemini-4-neon")
        self.assertGreater(len(plan.steps), 0)

        receipt = orchestrator.execute_plan(plan)
        self.assertEqual(receipt.status, "COMPLETED")
        self.assertEqual(len(receipt.build_results), len(plan.steps))
        self.assertEqual(receipt.build_results[0].builder_model, "gemini-4-hydrogen")

    def test_03_teamwork_state_machine(self):
        """Feature 3: /teamwork runs projects milestone by milestone with persistence."""
        chk_dir = os.path.join(self.test_scratch, "teamwork")
        session = TeamworkSession("cloud-migration", chk_dir)
        self.assertEqual(len(session.milestones), 5)
        self.assertEqual(session.get_progress_pct(), 0.0)

        # Advance milestone 1
        m1 = session.advance_milestone("M1", "Signed architecture specifications")
        self.assertEqual(m1.status, MilestoneStatus.COMPLETED)
        self.assertEqual(session.get_progress_pct(), 20.0)

        # Re-instantiate session from disk checkpoint
        resumed = TeamworkSession("cloud-migration", chk_dir)
        self.assertEqual(resumed.get_progress_pct(), 20.0)

    def test_04_marketplace_bundler(self):
        """Feature 4: Marketplace plugins bundle MCP, rules, and agents."""
        out_dir = os.path.join(self.test_scratch, "plugins")
        manifest = MarketplacePluginManifest(
            name="security-guard",
            version="1.0.0",
            description="Zero-trust security scanner",
            author="DevSecOps",
            mcp_servers=[{"name": "trivy-mcp", "command": "trivy"}],
            rules=["# Security Invariant\nNever commit private keys."],
            agents=[{"name": "auditor", "role": "Security Auditor"}]
        )
        bundle_dir = MarketplaceBundler.create_bundle(manifest, out_dir)
        val = MarketplaceBundler.validate_plugin(bundle_dir)
        self.assertTrue(val["valid"])
        self.assertEqual(val["rules_count"], 1)
        self.assertEqual(val["agents_count"], 1)
        self.assertEqual(val["mcp_count"], 1)

    def test_05_workflow_runner(self):
        """Feature 5: /run-workflow writes a script for jobs you repeat."""
        engine = WorkflowEngine("PR Batch Linter")
        receipt = engine.execute_pipeline(
            items=["PR #1", "PR #2", "PR #3"],
            stages=[
                {"name": "Lint Check", "fn": lambda x: f"{x} [LINT: PASS]"},
                {"name": "Type Check", "fn": lambda x: f"{x} [TYPE: PASS]"}
            ]
        )
        self.assertEqual(receipt.status, "COMPLETED")
        self.assertEqual(len(receipt.stages), 2)
        self.assertEqual(len(receipt.stages[1].output), 3)

    def test_06_btw_sidecar(self):
        """Feature 6: /btw answers a side question without stopping the main run."""
        engine = BtwSidecarEngine()
        resp = engine.ask_side_question("What is the timeout for HTTP/2 keep-alive?")
        self.assertTrue(resp.main_context_preserved)
        self.assertIn("resolved cleanly", resp.response)
        self.assertEqual(len(engine.isolated_history), 1)

    def test_07_browser_headless_tester(self):
        """Feature 7: /browser clicks through app and validates before done."""
        tester = HeadlessBrowserTester()
        local_html = os.path.join(self.test_scratch, "test_page.html")
        with open(local_html, "w") as f:
            f.write("<html><head><title>Test App</title></head><body><h1>Hello World</h1></body></html>")
        receipt = tester.inspect_url(f"file://{local_html}", timeout=10)
        self.assertEqual(receipt.validation_status, "PASSED")
        self.assertEqual(receipt.title, "Test App")
        self.assertGreater(len(receipt.steps_executed), 0)

    def test_08_goal_completion_loop(self):
        """Feature 8: /goal keeps agent working until tests show 100% pass."""
        engine = GoalEngine(max_iterations=4)
        receipt = engine.pursue_goal_until_pass(
            goal_statement="Fix off-by-one index error",
            test_runner_fn=lambda c: (5, 5, "All tests passed") if "len(arr)" in c else (3, 5, "2 failed"),
            code_mutator_fn=lambda idx, c: "for i in range(len(arr)):" if idx >= 2 else "for i in range(len(arr) + 1):"
        )
        self.assertTrue(receipt.resolved)
        self.assertEqual(receipt.final_pass_rate_pct, 100.0)

    def test_09_learn_rule_distiller(self):
        """Feature 9: /learn turns corrections into rules."""
        rules_dir = os.path.join(self.test_scratch, "rules")
        distiller = LearnRuleDistiller(rules_dir)
        rule = distiller.distill_correction(
            user_feedback="Always link files with absolute paths",
            context_mistake="[link](relative/path.md)",
            correct_behavior="[link](file:///absolute/path.md)"
        )
        self.assertIn("Learned Rule", rule.markdown_content)
        rules = distiller.list_learned_rules()
        self.assertEqual(len(rules), 1)

    def test_10_remote_control_and_automations(self):
        """Feature 10: Remote Control lets you check agents from phone & schedule jobs."""
        mesh = RemoteControlMesh()
        job = mesh.schedule_automation("Health Audit", 60)
        res = mesh.trigger_scheduled_job(job.job_id)
        self.assertEqual(res["status"], "SUCCESS")
        summary = mesh.get_mobile_dashboard_summary()
        self.assertIn("active_agents", summary)
        self.assertEqual(summary["automations_count"], 1)

    def test_11_http_api_endpoints(self):
        """Integration test for HTTP server exposing all 10 primitives."""
        _RATE_BUCKETS.clear()
        server = ThreadingHTTPServer(("127.0.0.1", 0), HubRequestHandler)
        port = server.server_address[1]
        t = threading.Thread(target=server.serve_forever, daemon=True)
        t.start()
        time.sleep(0.3)

        try:
            # Test GET /api/status
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/status") as resp:
                self.assertEqual(resp.status, 200)
                data = json.loads(resp.read().decode())
                self.assertEqual(data["status"], "healthy")

            # Test POST /api/execute/all
            req = urllib.request.Request(f"http://127.0.0.1:{port}/api/execute/all", data=b"{}", headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req) as resp:
                self.assertEqual(resp.status, 200)
                res = json.loads(resp.read().decode())
                self.assertEqual(res["status"], "ALL_10_PRIMITIVES_VERIFIED")
                self.assertEqual(len(res["results"]), 10)
        finally:
            server.shutdown()
            server.server_close()

    def test_12_cqrs_browser_cache_and_metrics(self):
        """Verify CQRS SHA-256 cache hit on /browser and Prometheus /metrics exposition."""
        _RATE_BUCKETS.clear()
        server = ThreadingHTTPServer(("127.0.0.1", 0), HubRequestHandler)
        port = server.server_address[1]
        t = threading.Thread(target=server.serve_forever, daemon=True)
        t.start()
        time.sleep(0.2)

        try:
            # First call populates or hits cache; second call MUST be cache_hit=True
            for _ in range(2):
                req = urllib.request.Request(f"http://127.0.0.1:{port}/api/execute/browser", data=b"{}")
                with urllib.request.urlopen(req) as resp:
                    self.assertEqual(resp.status, 200)
                    data = json.loads(resp.read().decode())
            self.assertTrue(data.get("cache_hit"), "Second /browser call should hit SHA-256 CQRS cache")

            with urllib.request.urlopen(f"http://127.0.0.1:{port}/metrics") as resp:
                self.assertEqual(resp.status, 200)
                metrics_txt = resp.read().decode()
                self.assertIn("hub_requests_total", metrics_txt)
                self.assertIn("hub_browser_cache_hits_total", metrics_txt)
        finally:
            server.shutdown()
            server.server_close()

    def test_13_optional_auth_and_rate_limit(self):
        """Verify optional HUB_API_TOKEN Bearer guard and per-IP rate limiting (429)."""
        _RATE_BUCKETS.clear()
        server = ThreadingHTTPServer(("127.0.0.1", 0), HubRequestHandler)
        port = server.server_address[1]
        t = threading.Thread(target=server.serve_forever, daemon=True)
        t.start()
        time.sleep(0.2)

        old_tok = os.environ.get("HUB_API_TOKEN")
        old_max = os.environ.get("HUB_RATE_LIMIT_MAX")
        try:
            os.environ["HUB_API_TOKEN"] = "test-secret-token"
            os.environ["HUB_RATE_LIMIT_MAX"] = "2"

            # 1st request without token -> 401
            req1 = urllib.request.Request(f"http://127.0.0.1:{port}/api/execute/btw", data=b"{}")
            with self.assertRaises(urllib.error.HTTPError) as ctx1:
                urllib.request.urlopen(req1)
            self.assertEqual(ctx1.exception.code, 401)

            # 2nd request with valid token -> 200
            req2 = urllib.request.Request(
                f"http://127.0.0.1:{port}/api/execute/btw",
                data=b"{}",
                headers={"Authorization": "Bearer test-secret-token"},
            )
            with urllib.request.urlopen(req2) as resp2:
                self.assertEqual(resp2.status, 200)

            # 3rd request -> 429 rate limited
            req3 = urllib.request.Request(
                f"http://127.0.0.1:{port}/api/execute/btw",
                data=b"{}",
                headers={"Authorization": "Bearer test-secret-token"},
            )
            with self.assertRaises(urllib.error.HTTPError) as ctx3:
                urllib.request.urlopen(req3)
            self.assertEqual(ctx3.exception.code, 429)
        finally:
            if old_tok is None:
                os.environ.pop("HUB_API_TOKEN", None)
            else:
                os.environ["HUB_API_TOKEN"] = old_tok
            if old_max is None:
                os.environ.pop("HUB_RATE_LIMIT_MAX", None)
            else:
                os.environ["HUB_RATE_LIMIT_MAX"] = old_max
            _RATE_BUCKETS.clear()
            server.shutdown()
            server.server_close()

if __name__ == "__main__":
    unittest.main()
