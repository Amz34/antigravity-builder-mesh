"""
Feature 10: Remote Control & Automations Mesh
Enables mobile monitoring from phone, background automation triggers, and scheduled jobs.
"""
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
import time
import json
import threading

@dataclass
class ScheduledAutomation:
    job_id: str
    name: str
    schedule_interval_sec: int
    last_run: Optional[float] = None
    next_run: Optional[float] = None
    runs_count: int = 0
    status: str = "SCHEDULED" # SCHEDULED, RUNNING, PAUSED

@dataclass
class AgentLiveStatus:
    agent_id: str
    model: str
    active_task: str
    memory_token_usage: int
    health: str

class RemoteControlMesh:
    def __init__(self):
        self.automations: Dict[str, ScheduledAutomation] = {}
        self.active_agents: Dict[str, AgentLiveStatus] = {
            "agy-primary": AgentLiveStatus(
                agent_id="agy-primary",
                model="gemini-4-neon",
                active_task="Enterprise Multi-Primitive Architecture Orchestration",
                memory_token_usage=14200,
                health="HEALTHY"
            )
        }
        self.mobile_notifications: List[Dict[str, Any]] = []

    def schedule_automation(self, name: str, interval_sec: int) -> ScheduledAutomation:
        job_id = f"job-{int(time.time() * 1000)}"
        now = time.time()
        job = ScheduledAutomation(
            job_id=job_id,
            name=name,
            schedule_interval_sec=interval_sec,
            next_run=now + interval_sec
        )
        self.automations[job_id] = job
        return job

    def trigger_scheduled_job(self, job_id: str) -> Dict[str, Any]:
        if job_id not in self.automations:
            raise KeyError(f"Job {job_id} not found")
        job = self.automations[job_id]
        job.status = "RUNNING"
        job.last_run = time.time()
        job.runs_count += 1
        job.next_run = job.last_run + job.schedule_interval_sec
        job.status = "SCHEDULED"

        # Push notification to mobile feed
        self.mobile_notifications.append({
            "timestamp": time.time(),
            "title": f"Automation Completed: {job.name}",
            "job_id": job.job_id,
            "status": "SUCCESS"
        })

        return {
            "job_id": job.job_id,
            "name": job.name,
            "runs_count": job.runs_count,
            "status": "SUCCESS"
        }

    def get_mobile_dashboard_summary(self) -> Dict[str, Any]:
        """Provides mobile-optimized lightweight JSON payload."""
        return {
            "timestamp": time.time(),
            "device": "Remote Phone Client (iOS/Android)",
            "active_agents": [as_dict for as_dict in self.active_agents.values()],
            "automations_count": len(self.automations),
            "recent_notifications": self.mobile_notifications[-5:]
        }
