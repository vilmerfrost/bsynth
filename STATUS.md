# bsynth Status

- **Toolchain:** Blood `0.0.23`
- **Status:** Bootstrapped — ready for **Slice 0 (Deterministic Chaos Engine, CrashFs, Automatic Shrinker & 3 Reference Models)**

## Milestones

| Milestone | Status | Notes |
|---|---|---|
| Repo bootstrap & architecture | Done | Standalone Blood package + `DESIGN.md` / `PLAN.md` |
| **Slice 0:** `CrashFs` + `DetClock` + chaos scheduler + delta-debugging shrinker + 3 buggy/fixed model pairs (`lock-lease`, `lane-handoff`, `queue-worker`) | Next | Target: `>=10k` timelines/sec, shrunk `<=5`-step proofs, `100%` deterministic replay |
| **Slice 1:** Real-repo target adapter (drive real Python/Blood lock/lane/queue code under chaos) | Planned | Connects directly to live repo state machines |
| **Slice 2:** Overnight autonomous `gpt-6.3-astra` fix-and-draft-PR loop | Planned | Wake up to 4-step proof + regression test + green draft PR |
