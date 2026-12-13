# Architecture (clean-room package)

## Layers

1. **domain** – pure functions and value types (`route_task`, `Gear`, `TaskEnvelope`, `ProvenanceRecord`). No I/O.
2. **ports** – protocols only (`ModelProvider`, `ProvenanceStore`, `KnowledgeMemory`, `Sandbox`).
3. **adapters** – concrete implementations (stubs, in-memory stores, `HostSandbox`).
4. **app** – orchestration, escalation policy, sensitivity map, hash-chained ledger.
5. **infra** – canonical JSON + SHA-256, best-effort redaction.

## Authority boundary

- The router is **advisory**. Brain-C (or a human) may ignore or override any `GearDecision`.
- The ledger records what was advised and what happened; it never grants capability.
- The sandbox port is the only place side-effects occur. The clean-room `HostSandbox` deliberately restricts the command set and keeps workspaces under a single root.

## Relation to DualBrain / StackAlign / GCPU

- DualBrain supplies the Brain-C / Brain-L loop and the policy surface.
- 5-Senses is the intended long-term home for the sensitivity map (via `KnowledgeMemory`).
- StackAlign supplies host gates and fingerprints; this package assumes the same SHA-256 canonical-JSON style.
- GCPU (if present) would implement the same `Sandbox` port with GPU-resident semantics. This package does **not** contain or derive from GCPU source.

## What “clean-room” means here

The host sandbox and the integration code were written from the published behavioural description of an agent sandbox (isolated workspace, CoW fork, restricted tools, provenance) without reading or copying Generated-Computers/GCPU source. They are intentionally incomplete relative to a real GPU OS; they exist so the gear router and ledger can be exercised end-to-end on ordinary hardware.
