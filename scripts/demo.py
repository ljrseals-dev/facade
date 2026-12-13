"""Simulates Brain-C -> router -> agent -> optional sandbox and prints the provenance chain."""
from __future__ import annotations

import itertools
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from genius_brain.adapters.host_sandbox import HostSandbox
from genius_brain.adapters.in_memory_knowledge import InMemoryKnowledgeMemory
from genius_brain.adapters.in_memory_provenance_store import InMemoryProvenanceStore
from genius_brain.adapters.stub_model_provider import StubModelProvider
from genius_brain.app.ledger import ProvenanceLedger
from genius_brain.app.orchestrator import Orchestrator
from genius_brain.domain.models import FailureKind, RiskClass, TaskEnvelope


def main() -> int:
    ticks = itertools.count()
    store = InMemoryProvenanceStore()
    ledger = ProvenanceLedger(store, clock=lambda: f"2026-01-01T00:00:{next(ticks):02d}Z")
    provider = StubModelProvider([FailureKind.COMPILE, FailureKind.SECURITY_FLAG, None])
    sandbox = HostSandbox()
    orch = Orchestrator(provider, ledger, memory=InMemoryKnowledgeMemory(), sandbox=sandbox)

    env = TaskEnvelope(
        task_id="demo-1",
        goal="Refactor the auth middleware",
        risk_class=RiskClass.REASONING,
        token_budget=8192,
        features=("task:refactor", "lang:python"),
    )
    result = orch.run(env, sandbox_command=["echo", "hello from clean-room sandbox"])

    if result.succeeded:
        ledger.append(
            "brain_c_approval",
            env.task_id,
            result.final_decision.gear,
            outcome="approved (STUB human approval)",
        )

    print("=== Provenance chain ===")
    print(f"{'#':>2}  {'event':<18} {'gear':<5} {'sha256':<14} {'prev':<14} detail")
    for r in ledger.records():
        detail = r.outcome
        if r.event == "gear_change":
            detail = f"{r.extra.get('from_gear')}->{r.extra.get('to_gear')} ({r.failure_kind.value if r.failure_kind else ''})"
        elif r.failure_kind:
            detail = f"{r.outcome} {r.failure_kind.value}"
        print(
            f"{r.index:>2}  {r.event:<18} {(r.gear.value if r.gear else '-'):<5} "
            f"{r.sha256[:12]}.. {r.prev_hash[:12]}.. {detail} spend={r.token_spend}"
        )
    print(f"\nsucceeded={result.succeeded} attempts={result.attempts} final_gear={result.final_decision.gear.value}")
    print(f"sandbox_output={result.sandbox_output!r}")
    print(f"max_tokens per attempt: {[d.max_tokens for d in provider.calls]}")

    print("\n=== Gear sensitivity map ===")
    for _ in range(3):
        orch.record_paired_run(env, low_score=0.55, max_score=0.90)
    nxt = orch.run(
        TaskEnvelope("demo-2", "Refactor billing", RiskClass.REASONING, 8192, features=env.features)
    )
    print(f"demo-2 routed to {nxt.final_decision.gear.value}: {nxt.final_decision.rationale}")

    ok = ledger.verify()
    print(f"\nchain verified: {ok} ({len(ledger.records())} records, head={ledger.head[:16]}..)")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
