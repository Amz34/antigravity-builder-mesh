"""
Feature 3: /teamwork Long-Running Milestone State Machine
Runs projects that take hours or days, milestone by milestone with disk checkpointing.
"""
from dataclasses import dataclass, field, asdict
from typing import List, Dict, Optional, Any
import time
import os
import json

class MilestoneStatus:
    PENDING = "PENDING"
    IN_PROGRESS = "IN_PROGRESS"
    VALIDATING = "VALIDATING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"

@dataclass
class Milestone:
    id: str
    name: str
    description: str
    status: str = MilestoneStatus.PENDING
    artifacts: List[str] = field(default_factory=list)
    started_at: Optional[float] = None
    completed_at: Optional[float] = None
    retries: int = 0

class TeamworkSession:
    def __init__(self, project_name: str, checkpoint_dir: str):
        self.project_name = project_name
        self.checkpoint_dir = checkpoint_dir
        self.checkpoint_file = os.path.join(checkpoint_dir, f"{project_name}_teamwork.json")
        self.milestones: List[Milestone] = []
        os.makedirs(checkpoint_dir, exist_ok=True)
        self.load_or_initialize()

    def load_or_initialize(self):
        if os.path.exists(self.checkpoint_file):
            with open(self.checkpoint_file, "r") as f:
                data = json.load(f)
                self.milestones = [Milestone(**m) for m in data.get("milestones", [])]
        else:
            self.milestones = [
                Milestone("M1", "Discovery & Requirements", "Map business constraints and inputs"),
                Milestone("M2", "Foundation Architecture", "Design data models and contracts"),
                Milestone("M3", "Core Implementation", "Write production modules and interfaces"),
                Milestone("M4", "Automated QA Verification", "Execute comprehensive E2E tests"),
                Milestone("M5", "Production Deployment", "Generate release bundle and runbooks")
            ]
            self.save()

    def save(self):
        data = {
            "project_name": self.project_name,
            "last_updated": time.time(),
            "milestones": [asdict(m) for m in self.milestones]
        }
        with open(self.checkpoint_file, "w") as f:
            json.dump(data, f, indent=2)

    def advance_milestone(self, milestone_id: str, artifact: str) -> Milestone:
        """Advance a milestone from pending to completed, recording artifacts."""
        for m in self.milestones:
            if m.id == milestone_id:
                m.status = MilestoneStatus.COMPLETED
                m.completed_at = time.time()
                m.artifacts.append(artifact)
                self.save()
                return m
        raise ValueError(f"Milestone {milestone_id} not found")

    def get_progress_pct(self) -> float:
        if not self.milestones:
            return 0.0
        completed = sum(1 for m in self.milestones if m.status == MilestoneStatus.COMPLETED)
        return round((completed / len(self.milestones)) * 100.0, 1)
