# Genius Brain + Clean-Room Sandbox Façade

Advisory reasoning-gear router (low / high / max) with hash-chained provenance, plus a minimal independent host-side agent-sandbox port.

This is **not** GCPU. GCPU is a GPU-resident agent OS (Generated-Computers/GCPU, Apache-2.0). This package is a pure-Python planning + provenance layer that can sit *above* any execution backend (host processes, DualBrain sandbox, BRICKS-64 microVM, or a real GCPU node).

## Layout

```
genius_brain/
  domain/     pure routing, gears, models
  ports/      interfaces (ModelProvider, ProvenanceStore, KnowledgeMemory, Sandbox)
  adapters/   stubs + host sandbox
  app/        escalation, sensitivity map, ledger, orchestrator
  infra/      hashing, redaction
scripts/demo.py
tests/
docs/
```

## Quick start

```bash
pip install -e ".[dev]"
make test
make demo
```

## How it maps to the DualBrain line

| DualBrain / StackAlign concept | This package |
|--------------------------------|--------------|
| Brain-C (authority / policy)   | Caller supplies `RiskClass`; router never approves |
| Brain-L (generation)           | `ModelProvider` port (stub or real) |
| 5-Senses memory                | `KnowledgeMemory` port + sensitivity map snapshot |
| StackAlign gates               | `FailureKind` + escalation policy |
| Execution sandbox              | `Sandbox` port → `HostSandbox` (clean-room host CoW) |
| Provenance / Five-Nines        | Hash-chained `ProvenanceLedger` |

## What the clean-room sandbox does (and does not)

**Does**
- Create isolated workspaces under a root directory
- Fork via copy-on-write style snapshot (shutil + hardlink where possible)
- Run a restricted set of commands (python, echo, cat, ls) under a timeout
- Record outcome + token/time spend into the same provenance chain the router uses
- Enforce a simple policy gate (deny network, deny absolute paths outside workspace)

**Does not**
- Run inside the GPU or share a CUDA graph with the model
- Provide a full shell, git, or Python interpreter on-device
- Implement encrypted enclave semantics or RDMA
- Claim any of GCPU’s speed or isolation numbers

Use a real GCPU node (or DualBrain’s BRICKS-64 / KVM runner) when you need those properties.

## License

MIT for the code in this package. See ASSUMPTIONS.md for the design constraints and the explicit non-derivation from GCPU.
