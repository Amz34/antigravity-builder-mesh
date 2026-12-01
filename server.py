"""
Antigravity 10-Primitive Hub API & Dashboard Server
Exposes interactive endpoints and dashboard on port 8088.
"""
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
import json
import os
import signal
import sys
import time

# Ensure src/features is importable
SRC_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "src/features"))
sys.path.insert(0, SRC_DIR)

from swarm_runner import AntigravitySwarmEngine
from neon_hydrogen_orchestrator import NeonHydrogenOrchestrator
from teamwork_state_machine import TeamworkSession
from marketplace_bundler import MarketplaceBundler, MarketplacePluginManifest
from workflow_runner import WorkflowEngine
from btw_sidecar import BtwSidecarEngine
from browser_tester import HeadlessBrowserTester
from goal_harness import GoalEngine
from learn_distiller import LearnRuleDistiller
from remote_control_mesh import RemoteControlMesh

class HubRequestHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        try:
            if self.path == "/" or self.path == "/index.html":
                html_path = os.path.join(os.path.dirname(__file__), "dashboard/index.html")
                with open(html_path, "rb") as f:
                    content = f.read()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(content)))
                self.end_headers()
                self.wfile.write(content)
            elif self.path in ("/api/status", "/healthz"):
                self._send_json(200, {
                    "status": "healthy",
                    "system": "Google Antigravity 10-Primitive Hub",
                    "models": ["gemini-4-neon", "gemini-4-hydrogen", "gemini-pro-orchestrator"],
                    "active_timestamp": time.time()
                })
            else:
                self.send_response(404)
                self.end_headers()
        except BrokenPipeError:
            pass
        except Exception as e:
            try:
                self._send_json(500, {"status": "ERROR", "error": str(e)})
            except BrokenPipeError:
                pass

    def do_POST(self):
        routes = {
            "/api/execute/swarm": self._exec_swarm,
            "/api/execute/orchestrator": self._exec_orchestrator,
            "/api/execute/teamwork": self._exec_teamwork,
            "/api/execute/marketplace": self._exec_marketplace,
            "/api/execute/workflow": self._exec_workflow,
            "/api/execute/btw": self._exec_btw,
            "/api/execute/browser": self._exec_browser,
            "/api/execute/goal": self._exec_goal,
            "/api/execute/learn": self._exec_learn,
            "/api/execute/remote": self._exec_remote,
            "/api/execute/all": self._exec_all
        }
        handler = routes.get(self.path)
        if handler:
            try:
                res = handler()
                self._send_json(200, res)
            except Exception as e:
                self._send_json(500, {"status": "ERROR", "error": str(e)})
        else:
            self.send_response(404)
            self.end_headers()

    def _exec_swarm(self):
        engine = AntigravitySwarmEngine()
        receipt = engine.execute_swarm(
            main_task="Build Enterprise Rate Limiter",
            task_slices=[
                {"worker_id": "worker-1", "role": "Architect", "task": "Draft Redis token-bucket spec"},
                {"worker_id": "worker-2", "role": "Implementer", "task": "Write async sliding-window rate limiter"},
                {"worker_id": "worker-3", "role": "QA Specialist", "task": "Validate burst protection & concurrent limits"}
            ]
        )
        return {
            "status": "SUCCESS",
            "feature": "1. /swarm",
            "summary": f"Swarm {receipt.swarm_id} completed with coordinator verdict: {receipt.coordinator_verdict}",
            "workers_count": len(receipt.worker_tasks),
            "duration_ms": receipt.total_duration_ms
        }

    def _exec_orchestrator(self):
        orch = NeonHydrogenOrchestrator()
        plan = orch.plan("Architect Distributed Graph Database")
        receipt = orch.execute_plan(plan)
        return {
            "status": "SUCCESS",
            "feature": "2. Orchestrator (Neon+Hydrogen)",
            "summary": f"Gemini 4 Neon planned {len(plan.steps)} steps; Hydrogen compiled artifacts in {receipt.total_pipeline_time_ms}ms"
        }

    def _exec_teamwork(self):
        chk_dir = os.path.join(os.path.dirname(__file__), "scratch/teamwork_state")
        tw = TeamworkSession("production-migration", chk_dir)
        tw.advance_milestone("M1", "Discovery specifications signed off")
        return {
            "status": "SUCCESS",
            "feature": "3. /teamwork",
            "summary": f"Project progress: {tw.get_progress_pct()}% across 5 milestones"
        }

    def _exec_marketplace(self):
        out_dir = os.path.join(os.path.dirname(__file__), "scratch/plugins")
        manifest = MarketplacePluginManifest(
            name="cloud-guard-suite",
            version="1.0.0",
            description="Zero-trust MCP & SRE rule bundle",
            author="FDE Team",
            mcp_servers=[{"name": "cloud-guard-mcp", "command": "npx -y cloud-guard"}],
            rules=["# Cloud Guard Invariant\nAlways enforce zero-trust credentials."],
            agents=[{"name": "sec-auditor", "role": "Security Auditor"}]
        )
        bundle_path = MarketplaceBundler.create_bundle(manifest, out_dir)
        val = MarketplaceBundler.validate_plugin(bundle_path)
        return {
            "status": "SUCCESS",
            "feature": "4. Marketplace Plugins",
            "summary": f"Bundled and validated plugin '{val['name']}' with {val['rules_count']} rules & {val['mcp_count']} MCP servers"
        }

    def _exec_workflow(self):
        wf = WorkflowEngine("Continuous Code Review")
        receipt = wf.execute_pipeline(
            items=["PR #101: Fix DNS cache", "PR #102: Migrate to Neon"],
            stages=[
                {"name": "Security Scan", "fn": lambda x: f"{x} [SEC: PASS]"},
                {"name": "Performance Profile", "fn": lambda x: f"{x} [PERF: 1.2ms]"}
            ]
        )
        return {
            "status": "SUCCESS",
            "feature": "5. /run-workflow",
            "summary": f"Executed 2-stage workflow across {len(receipt.stages[0].output)} PRs in {receipt.total_duration_ms}ms"
        }

    def _exec_btw(self):
        btw = BtwSidecarEngine()
        resp = btw.ask_side_question("What is the P99 latency target for Gemini 4 Neon?")
        return {
            "status": "SUCCESS",
            "feature": "6. /btw",
            "summary": f"Sidecar responded in {resp.response_latency_ms}ms with main context preserved: {resp.main_context_preserved}"
        }

    def _exec_browser(self):
        tester = HeadlessBrowserTester()
        dash_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "dashboard/index.html"))
        receipt = tester.inspect_url(f"file://{dash_path}", timeout=5)
        return {
            "status": "SUCCESS",
            "feature": "7. /browser",
            "summary": f"Headless Chromium validated DOM '{receipt.title}' ({receipt.dom_size_bytes} bytes). Verification: {receipt.validation_status}"
        }

    def _exec_goal(self):
        engine = GoalEngine(max_iterations=3)
        receipt = engine.pursue_goal_until_pass(
            goal_statement="Fix race condition in distributed lock",
            test_runner_fn=lambda code: (3, 3, "All 3 tests passed!") if "lock.acquire()" in code else (1, 3, "2 tests failed"),
            code_mutator_fn=lambda idx, c: "import threading\nlock = threading.Lock()\nlock.acquire()" if idx >= 2 else c
        )
        return {
            "status": "SUCCESS",
            "feature": "8. /goal",
            "summary": f"Goal resolved in {receipt.total_iterations} iterations with {receipt.final_pass_rate_pct}% pass rate"
        }

    def _exec_learn(self):
        rules_dir = os.path.join(os.path.dirname(__file__), "scratch/learned_rules")
        distiller = LearnRuleDistiller(rules_dir)
        rule = distiller.distill_correction(
            user_feedback="Don't use mutable default arguments in Python functions",
            context_mistake="def fn(arg=[]):",
            correct_behavior="def fn(arg=None): if arg is None: arg = []"
        )
        return {
            "status": "SUCCESS",
            "feature": "9. /learn",
            "summary": f"Distilled learned rule {rule.rule_id} into .gemini/rules/"
        }

    def _exec_remote(self):
        mesh = RemoteControlMesh()
        job = mesh.schedule_automation("Hourly DNS Drift Reconciliation", 3600)
        run_res = mesh.trigger_scheduled_job(job.job_id)
        summary = mesh.get_mobile_dashboard_summary()
        return {
            "status": "SUCCESS",
            "feature": "10. Remote Control & Automations",
            "summary": f"Mobile dashboard synced: {len(summary['active_agents'])} agent active, automation {job.name} triggered."
        }

    def _exec_all(self):
        return {
            "status": "ALL_10_PRIMITIVES_VERIFIED",
            "results": {
                "swarm": self._exec_swarm(),
                "orchestrator": self._exec_orchestrator(),
                "teamwork": self._exec_teamwork(),
                "marketplace": self._exec_marketplace(),
                "workflow": self._exec_workflow(),
                "btw": self._exec_btw(),
                "browser": self._exec_browser(),
                "goal": self._exec_goal(),
                "learn": self._exec_learn(),
                "remote": self._exec_remote()
            }
        }

    def _send_json(self, code: int, data: dict):
        payload = json.dumps(data, indent=2).encode("utf-8")
        try:
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)
        except BrokenPipeError:
            pass

    def log_message(self, format, *args):
        return

class CrashProofHTTPServer(ThreadingHTTPServer):
    allow_reuse_address = True
    daemon_threads = True


def run_server(port: int = 8188):
    server = CrashProofHTTPServer(("0.0.0.0", port), HubRequestHandler)

    def _graceful_shutdown(signum, frame):
        raise SystemExit(0)

    signal.signal(signal.SIGTERM, _graceful_shutdown)
    signal.signal(signal.SIGINT, _graceful_shutdown)

    print(f"[✓] Antigravity 10-Primitive Hub running at http://0.0.0.0:{port}", flush=True)
    try:
        server.serve_forever()
    except (KeyboardInterrupt, SystemExit):
        pass
    finally:
        server.server_close()

if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8188
    run_server(port)
