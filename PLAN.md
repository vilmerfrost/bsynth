# bsynth — Master Execution Plan (Slice 0 -> Slice 2)

> **Purpose:** Self-contained, agent-executable build plan for `bsynth` so any fresh session can pick up the next slice immediately.
>
> **Companion docs:** [DESIGN.md](DESIGN.md) · [STATUS.md](STATUS.md)

---

## Non-Negotiable Rules (Every Slice)
1. **100% deterministic replay:** Every discovered failure MUST reproduce 100/100 times from its printed seed (`bsynth replay --model <M> --seed <S>`).
2. **Minimal counterexamples:** Never dump a 200-step trace when a 4-step trace triggers the exact same invariant violation — always delta-debug/shrink before reporting.
3. **Zero false positives:** An invariant violation must correspond to a genuine broken state (dual owners, lost committed state, corrupted file after crash, double-applied idempotent job), verified on both a deliberately buggy variant (MUST catch!) and a hardened reference variant (MUST pass 100,000 runs cleanly!).
4. **Blazing speed:** Target `>= 10,000` simulated timelines/sec in `<30 MB` RAM so 100k-timeline sweeps finish in seconds.
5. **Public-repo hygiene:** Zero private client names, hostnames, secrets, or personal absolute paths committed to the repo.

---

## Slice 0 — Deterministic Chaos Engine, CrashFs, Automatic Shrinker & 3 Reference Models (NEXT)
**Goal:** Build the core pure-Blood deterministic chaos simulator (`engine.blood`), crash-injectable filesystem (`crash_fs.blood`), delta-debugging trace shrinker (`shrink.blood`), and CLI (`bsynth hunt`, `bsynth replay`, `bsynth brief`) — proven end-to-end on 3 realistic distributed/multi-agent state-machine models (each with both a **buggy** version that `bsynth` catches & shrinks to <=5 steps, AND a **fixed** version that survives 50,000+ chaos timelines cleanly!).

### 0.1 Deterministic Virtual Clock & Crash-Injectable Filesystem (`crash_fs.blood`)
- Virtual monotonic clock (`DetClock`) with arbitrary forward jumps (TTL/lease expiry testing in `0.000 ms`).
- In-memory `CrashFs` tracking `durable` (fsync'd) vs `pending` (unflushed) file state:
  - Supports `write_direct` (non-atomic overwrite — vulnerable to partial truncation on crash!), `write_atomic` (temp + fsync + atomic rename), `read`, `unlink`, `crash()` (drops unflushed writes or truncates in-flight direct writes).

### 0.2 Chaos Scheduler, Invariant Checker & Automatic Shrinker (`engine.blood`, `shrink.blood`)
- Seeded deterministic PRNG + schedule generator running `N` timelines (`--runs 10000`, `--max-steps 40`, `--seed S`).
- Automatic **delta-debugging shrinker**: when any timeline breaks an invariant at step `k`, iteratively removes irrelevant steps and tightens clock jumps while re-verifying the exact invariant still breaks — shrinking 35-step traces down to minimal **3–5 step proofs**!
- Exact `bsynth replay --model <name> --seed <hex>` reproducing the shrunk counterexample deterministically.
- `bsynth brief` exporting a clean Markdown + `--json` agent-fix packet (ready for an autonomous fix worker like `gpt-6.3-astra`).

### 0.3 Three Realistic Built-In Models (Buggy vs. Hardened Proof Pairs) (`models.blood`)
1. **`lock-lease` (Distributed File Lock + Lease Expiry + Reclaim):**
   - *Buggy:* non-atomic lock rewrite + naive stale-timestamp reclaim without fencing token -> `bsynth` finds `DUAL_LOCK_OWNER` / `CORRUPTED_LOCK_STATE` and shrinks it to <=5 steps!
   - *Fixed:* atomic write + monotonic fencing token + strict owner check -> passes `50,000` chaos runs with `0` violations!
2. **`lane-handoff` (Two-Phase Owner Handoff + Crash Mid-Transfer):**
   - *Buggy:* old owner releases before new owner persists adoption (or crashes mid-write) -> `bsynth` finds `ORPHANED_LANE` or `SPLIT_BRAIN_OWNER` in <=5 steps!
   - *Fixed:* atomic compare-and-swap adoption record + idempotent recovery -> passes `50,000` chaos runs cleanly!
3. **`queue-worker` (At-Least-Once Queue Delivery + Idempotent Job Commit):**
   - *Buggy:* non-idempotent check-then-write under duplicate delivery + crash -> `bsynth` finds `DOUBLE_APPLIED_SIDE_EFFECT` in <=5 steps!
   - *Fixed:* atomic dedup key + transactional state commit -> passes `50,000` chaos runs cleanly!

### 0.4 Verification & Live Benchmark
- Thorough unit tests (`synth_tests.blood`) covering CrashFs crash semantics, 100% deterministic seed replay, shrinker minimality (`shrunk_len <= 5`), all 3 buggy models caught & shrunk, all 3 fixed models passing cleanly, and `--json` brief round-trip.
- Run `blood check`, `blood lint`, `blood test`, and `blood build --release -o ./bsynth`.
- Run `./bsynth hunt --model lock-lease-buggy --runs 10000` AND `./bsynth hunt --model lock-lease-fixed --runs 50000` (and all 3 pairs) live to measure timelines/sec, shrunk proof length, and peak RSS; record in `STATUS.md` and commit cleanly on `main`.

---

## Slice 1 — Real Repo Adapter (Testing Live Python / Blood State Machines Directly)
- Add a clean adapter (`bsynth target --cmd ...` / `btest` Stage 2/3 `MemFs`/`DetClock` hook) so `bsynth` drives real repo code (`lanes`, `parent-lock`, `todo`, queue workers) under fault injection, not just models.

---

## Slice 2 — Overnight Autonomous Fix-and-PR Loop (`gpt-6.3-astra`)
- Automated overnight orchestrator: runs `bsynth hunt` on target repos -> on any shrunk counterexample, launches an isolated worktree running `gpt-6.3-astra` (`high`) with the proof packet -> verifies regression test fails before & passes after -> proves 50,000 chaos runs now pass -> opens a green draft PR.
