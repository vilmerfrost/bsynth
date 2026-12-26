# bsynth Status

- **Toolchain:** Blood `0.0.23`
- **Status:** **Slice 0 Complete** — `bsynth hunt`, `bsynth replay`, `bsynth brief`, `bsynth models` built, verified, and benchmarked on `main`. Ready for **Slice 1 (Real-Repo Target Adapter)**.

## Milestones

| Milestone | Status | Notes |
|---|---|---|
| Repo bootstrap & architecture | Done | Standalone Blood package + `DESIGN.md` / `PLAN.md` |
| **Slice 0:** `CrashFs` + `DetClock` + chaos scheduler + delta-debugging shrinker + 3 buggy/fixed model pairs (`lock-lease`, `lane-handoff`, `queue-worker`) | Done | `blood check`, `blood lint` (0 findings), `blood test` (10/10 passed), release binary (`441 KB`), **210k–1.05M timelines/sec** in **~2.1 MB** peak RSS |
| **Slice 1:** Real-repo target adapter (drive real Python/Blood lock/lane/queue code under chaos) | Next | Connects directly to live repo state machines |
| **Slice 2:** Overnight autonomous `gpt-6.3-astra` fix-and-draft-PR loop | Planned | Wake up to 4-step proof + regression test + green draft PR |

## Slice 0 Live Benchmark (`./bsynth`, release `-O3`, `--max-steps 40`)

Default sweep seed: `0x51a7000000000001`. Peak RSS across all runs: **2.06–2.08 MB** (`< 30 MB` target).

| Model | Runs | Throughput | Elapsed | Violations | Shrunk Proof | Replay Seed(s) |
|---|---:|---:|---:|---:|---|---|
| `lock-lease-buggy` | 10,000 | **854,679/sec** | 11.70 ms | 8,402 | `26 -> 2` (`CORRUPTED_LOCK_STATE`) / `25 -> 4` (`DUAL_LOCK_OWNER`, exact `100ms` TTL) | `0x51a7000000000001` (`CORRUPTED_LOCK_STATE`), `0x3f80a3e1d904ee28` (`DUAL_LOCK_OWNER`) |
| `lock-lease-fixed` | 50,000 | **451,829/sec** | 110.66 ms | **0** | PASS (`93,113` fenced writes) | — |
| `lane-handoff-buggy` | 10,000 | **897,266/sec** | 11.14 ms | 8,006 | `28 -> 2` (`SPLIT_BRAIN_OWNER`) / `9 -> 3` (`ORPHANED_LANE`) | `0xa3a4f09fe5d353f2` (`SPLIT_BRAIN_OWNER`), `0xd8bc7dec0c2ae72e` (`ORPHANED_LANE`) |
| `lane-handoff-fixed` | 50,000 | **210,232/sec** | 237.83 ms | **0** | PASS (`106,679` epoch-fenced commits) | — |
| `queue-worker-buggy` | 10,000 | **1,053,689/sec** | 9.49 ms | 7,480 | `26 -> 3` (`CORRUPTED_LEDGER_STATE`) / `25 -> 5` (`DOUBLE_APPLIED_SIDE_EFFECT`) | `0x51a7000000000001` (`CORRUPTED_LEDGER_STATE`), `0xa3a4f09fe5d353f2` (`DOUBLE_APPLIED_SIDE_EFFECT`) |
| `queue-worker-fixed` | 50,000 | **810,850/sec** | 61.66 ms | **0** | PASS (`110,196` atomic idempotent commits) | — |

## Quick Verification Commands

```sh
blood check && blood lint && blood test
blood build --release -o ./bsynth
./bsynth replay --model lock-lease-buggy --seed 0x3f80a3e1d904ee28
./bsynth replay --model lane-handoff-buggy --seed 0xd8bc7dec0c2ae72e
./bsynth brief  --model queue-worker-buggy --seed 0xa3a4f09fe5d353f2 --json
```
