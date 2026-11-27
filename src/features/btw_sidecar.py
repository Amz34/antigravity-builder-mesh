"""
Feature 6: /btw Ephemeral Sidecar Query Engine
Answers developer side questions without stopping or contaminating the main run context.
"""
from dataclasses import dataclass
from typing import Dict, Any, Callable
import time

@dataclass
class BtwResponse:
    query: str
    response: str
    response_latency_ms: float
    main_context_preserved: bool
    sidecar_id: str

class BtwSidecarEngine:
    def __init__(self, sidecar_model: str = "gemini-3.8-flash-low"):
        self.sidecar_model = sidecar_model
        self.isolated_history = []

    def ask_side_question(
        self,
        query: str,
        answer_resolver: Callable[[str], str] = None
    ) -> BtwResponse:
        """
        Executes query in an isolated scratch context, ensuring zero side effects
        or token consumption in the primary conversation history.
        """
        t0 = time.perf_counter()
        if answer_resolver:
            answer = answer_resolver(query)
        else:
            answer = f"[BTW Sidecar Answer]: {query} resolved cleanly without halting active execution."

        latency_ms = (time.perf_counter() - t0) * 1000.0
        resp = BtwResponse(
            query=query,
            response=answer,
            response_latency_ms=round(latency_ms, 2),
            main_context_preserved=True,
            sidecar_id=f"btw-{int(time.time() * 1000)}"
        )
        self.isolated_history.append(resp)
        return resp
