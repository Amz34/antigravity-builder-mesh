"""
Feature 9: /learn Correction-to-Rule Distillation Engine
Turns human corrections into persistent .gemini/rules/ so the agent never repeats mistakes.
"""
from dataclasses import dataclass
from typing import List, Dict, Any, Optional
import os
import time
import json

@dataclass
class DistilledRule:
    rule_id: str
    trigger_pattern: str
    invariant: str
    anti_pattern: str
    markdown_content: str
    created_at: float

class LearnRuleDistiller:
    def __init__(self, rules_dir: str):
        self.rules_dir = rules_dir
        os.makedirs(rules_dir, exist_ok=True)

    def distill_correction(
        self,
        user_feedback: str,
        context_mistake: str,
        correct_behavior: str
    ) -> DistilledRule:
        """
        Analyzes the user correction and extracts an atomic rule file.
        """
        rule_id = f"rule-{int(time.time())}"
        
        content = f"""---
title: "Learned Rule: {rule_id}"
description: "Automatically distilled from user correction."
trigger: "Whenever working with {context_mistake}"
---

# Invariant & Best Practice
**Guideline**: {correct_behavior}

## Anti-Pattern Avoided
- Never do: {context_mistake}
- User Feedback: "{user_feedback}"

## Verified Resolution
Enforced automatically across all subsequent turns and subagents.
"""
        file_path = os.path.join(self.rules_dir, f"{rule_id}.md")
        with open(file_path, "w") as f:
            f.write(content)

        return DistilledRule(
            rule_id=rule_id,
            trigger_pattern=context_mistake,
            invariant=correct_behavior,
            anti_pattern=context_mistake,
            markdown_content=content,
            created_at=time.time()
        )

    def list_learned_rules(self) -> List[str]:
        if not os.path.exists(self.rules_dir):
            return []
        return [f for f in os.listdir(self.rules_dir) if f.endswith(".md")]
