"""
Feature 8: /goal Autonomous Test-Driven Completion Loop
Keeps the agent working iteratively until the tests and build show the job is 100% done.
"""
from dataclasses import dataclass, field
from typing import List, Dict, Any, Callable
import time

@dataclass
class GoalIteration:
    iteration_index: int
    code_snapshot: str
    test_result_output: str
    passed_tests: int
    total_tests: int
    pass_rate_pct: float
    duration_ms: float

@dataclass
class GoalCompletionReceipt:
    goal_statement: str
    total_iterations: int
    final_pass_rate_pct: float
    resolved: bool
    iterations: List[GoalIteration]

class GoalEngine:
    def __init__(self, max_iterations: int = 5):
        self.max_iterations = max_iterations

    def pursue_goal_until_pass(
        self,
        goal_statement: str,
        test_runner_fn: Callable[[str], tuple[int, int, str]],
        code_mutator_fn: Callable[[int, str], str]
    ) -> GoalCompletionReceipt:
        """
        Iterates in a loop: mutates code, runs tests, inspects failures,
        repeating until 100% pass rate is achieved or max iterations reached.
        """
        iterations: List[GoalIteration] = []
        current_code = "# initial draft"
        resolved = False

        for idx in range(1, self.max_iterations + 1):
            t0 = time.perf_counter()
            current_code = code_mutator_fn(idx, current_code)
            passed, total, output = test_runner_fn(current_code)
            
            pass_rate = (passed / total * 100.0) if total > 0 else 0.0
            dur_ms = (time.perf_counter() - t0) * 1000.0

            it = GoalIteration(
                iteration_index=idx,
                code_snapshot=current_code,
                test_result_output=output,
                passed_tests=passed,
                total_tests=total,
                pass_rate_pct=round(pass_rate, 2),
                duration_ms=round(dur_ms, 2)
            )
            iterations.append(it)

            if pass_rate >= 100.0:
                resolved = True
                break

        return GoalCompletionReceipt(
            goal_statement=goal_statement,
            total_iterations=len(iterations),
            final_pass_rate_pct=iterations[-1].pass_rate_pct if iterations else 0.0,
            resolved=resolved,
            iterations=iterations
        )
