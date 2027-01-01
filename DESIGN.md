# bsynth Architecture & Design

## Core Thesis

Hunt real concurrency, crash-consistency, lock, and state-machine bugs **automatically in pure Blood `0.0.28+`** by exploring 10,000–100,000+ deterministic adversarial schedules (virtual clock jumps, partial-write crashes, concurrent lock claims, handoff races, duplicate queue deliveries), **shrinking any broken invariant to a minimal 2–5 step deterministic reproducer + replay seed**, and packaging a ready-to-fix agent brief (for `gpt-6.3-astra` overnight PR synthesis).

---

## Why Normal Unit Tests Miss Production Races

- Normal tests execute **1 lucky timeline** with zero power-loss crashes, zero clock skew, and zero adversarial interleavings.
- Real multi-agent and distributed systems fail on **4-step timing combinations**:
  - Worker A writes a non-atomic JSON state file -> crashes halfway -> Worker B reads truncated state,
  - Lane handoff starts while lease TTL expires -> split-brain dual owners,
  - Duplicate queue delivery races with an in-flight DB update -> double-apply or lost write,
  - Lock file claim + stale-reclaim race -> two writers holding the same lock simultaneously.

---

## Architecture

1. **Deterministic Chaos Engine (`engine.blood`):**
   - Seeded PRNG + deterministic virtual clock (`DetClock`) + crash-injectable in-memory filesystem/KV store (`CrashFs`: tracks buffered writes vs `fsync`'d state, supports mid-write truncation, missing `fsync` loss on crash, `rename` atomicity vs non-atomic rewrite, and `ENOSPC`/`EACCES` faults).
   - Runs **10,000–100,000+ simulated operation schedules per second** in `<20 MB` RAM across declarative state-machine models AND real CLI/Python target adapters.
2. **Automatic Minimal Counterexample Shrinker (`shrink.blood`):**
   - When a 50-step random chaos run violates an invariant (e.g., `dual_lock_owner`, `corrupted_json_state`, `lost_committed_write`, `double_applied_job`), `bsynth` automatically delta-debugs / shrinks the trace down to the **shortest exact minimal reproducer** (typically 2–5 steps!) and emits a 1-command deterministic replay seed (`bsynth replay --model <model> --seed 0x...`).
3. **Agent-Ready Proof Capsule (`brief.blood`):**
   - Outputs a crisp JSON + Markdown proof packet containing:
     - exact invariant violated,
     - minimal N-step counterexample trace,
     - deterministic `bsynth replay` command,
     - target files/invariants for an autonomous `gpt-6.3-astra` fix lane to write a regression test, implement the minimal fix, re-prove 100k chaos runs pass, and open a draft PR.
4. **Command line (`cli.blood`, `main.blood`):** one flag table per command drives `--help` and the argument check. A flag without help, or a flag that is ignored in silence, cannot exist.
5. **Advice (`advice.blood`):** severity from what the file is for, concrete fix guidance per finding (one-line code or prose for SQL/language rules), and the exact reason for each changed file that was not scanned.
