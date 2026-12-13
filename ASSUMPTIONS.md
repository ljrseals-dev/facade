# Assumptions
1. Minico M2 three-gear semantics (low/high/max) are the reference behavior.
2. Effort gear maps to max_tokens + sampling hints (temperature, top_p), not separate weights.
3. Brain-C may override router output; the router never approves or delivers. Security policy is authoritative.
4. RiskClass is provided by Brain-C; v1 has no independent classifier.
5. Feature tags are caller-supplied and normalized (lowercase, `k:v`).
6. Provenance is append-only and hash-chained; tamper-evidence beyond the chain relies on external anchoring (not in v1).
7. Stub provider stands in for Minico-class local and DeepSeek-class remote models; gate results (compile, security...) are simulated via `ProviderError`.
8. Sensitivity scores (0..1) come from Brain-C's evaluator. The map predicts only after >=3 low/max pairs (`min_pairs`).
9. Delta thresholds (>=0.30 max, >=0.15 high, <0.05 low) and gear budgets are untuned placeholders.
10. Compatibility with the existing StackAlign SHA-256 fingerprint format is assumed, not verified. Hash = SHA-256 of canonical JSON (sorted keys, no whitespace, UTF-8, no NaN) of the record body.
11. The `Orchestrator` is a stand-in for Brain-C's dispatch loop. The pure routing logic is `route_task` / `escalate`.

## Clean-room additions (this package)
12. The host-side `SandboxPort` / `HostSandbox` is an independent, clean-room façade. It does **not** implement GCPU's GPU-resident VFS, CUDA graph, or on-GPU tools. It provides CoW-style workspace forks via ordinary filesystem copy-on-write (or tmpfs snapshots) so genius-brain can exercise escalation and provenance against a real execution surface.
13. DualBrain / 5-Senses / StackAlign are treated as external ports. This package supplies the advisory gear router + ledger + a minimal sandbox adapter only.
14. No GCPU source, CUDA kernels, or Generated-Computers code is included or derived.
