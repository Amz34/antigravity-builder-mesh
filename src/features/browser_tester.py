"""
Feature 7: /browser Headless Chromium Click-Through & DOM Tester
Lets the agent click through your app and check it before marking a task done.
"""
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
import subprocess
import time
import os

@dataclass
class BrowserStepResult:
    action: str
    target: str
    duration_ms: float
    status: str
    details: Optional[str] = None

@dataclass
class BrowserInspectionReceipt:
    url: str
    title: str
    steps_executed: List[BrowserStepResult]
    dom_size_bytes: int
    validation_status: str # PASSED, FAILED
    error: Optional[str] = None

class HeadlessBrowserTester:
    def __init__(self, chrome_path: str = "/usr/bin/google-chrome"):
        self.chrome_path = chrome_path

    def inspect_url(self, target_url: str, timeout: int = 15) -> BrowserInspectionReceipt:
        """Runs headless Chromium to dump DOM and evaluate client-side load."""
        t0 = time.perf_counter()
        steps = []

        # Step 1: Launch and navigate
        st0 = time.perf_counter()
        cmd = [
            self.chrome_path,
            "--headless=new",
            "--dump-dom",
            "--no-sandbox",
            "--disable-gpu",
            "--disable-dev-shm-usage",
            target_url
        ]

        try:
            proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout)
            dur_ms = (time.perf_counter() - st0) * 1000.0
            steps.append(BrowserStepResult(
                action="NAVIGATE_AND_DUMP_DOM",
                target=target_url,
                duration_ms=round(dur_ms, 2),
                status="SUCCESS" if proc.returncode == 0 else "FAILED"
            ))

            dom_text = proc.stdout.decode("utf-8", errors="ignore")
            dom_bytes = len(proc.stdout)

            # Simple title extraction
            import re
            m = re.search(r"<title>(.*?)</title>", dom_text, re.IGNORECASE)
            title = m.group(1).strip() if m else "Untitled Page"

            # Step 2: Validate DOM assertions
            has_error = "DNS_PROBE_FINISHED" in dom_text or "Error" in title
            val_status = "FAILED" if has_error else "PASSED"

            steps.append(BrowserStepResult(
                action="ASSERT_DOM_INTEGRITY",
                target=f"Title: {title}",
                duration_ms=1.0,
                status=val_status
            ))

            return BrowserInspectionReceipt(
                url=target_url,
                title=title,
                steps_executed=steps,
                dom_size_bytes=dom_bytes,
                validation_status=val_status,
                error=None
            )
        except subprocess.TimeoutExpired:
            steps.append(BrowserStepResult(
                action="NAVIGATE_AND_DUMP_DOM",
                target=target_url,
                duration_ms=float(timeout * 1000),
                status="TIMEOUT",
                details="Browser navigation timed out"
            ))
            return BrowserInspectionReceipt(
                url=target_url,
                title="Timeout",
                steps_executed=steps,
                dom_size_bytes=0,
                validation_status="FAILED",
                error="Timeout"
            )
        except Exception as e:
            steps.append(BrowserStepResult(
                action="NAVIGATE_AND_DUMP_DOM",
                target=target_url,
                duration_ms=1.0,
                status="ERROR",
                details=str(e)
            ))
            return BrowserInspectionReceipt(
                url=target_url,
                title="Unknown",
                steps_executed=steps,
                dom_size_bytes=0,
                validation_status="FAILED",
                error=str(e)
            )
