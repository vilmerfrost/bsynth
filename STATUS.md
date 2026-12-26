# bsynth Status

- **Toolchain:** Blood `0.0.23`
- **Status:** **Slice 2 / Level 3 (`bsynth pr-check` + `bsynth nightwatch`) Complete** — `bsynth hunt`, `bsynth replay`, `bsynth brief`, `bsynth target`, `bsynth scan`, `bsynth pr-check`, `bsynth nightwatch`, `bsynth models` built, verified, and benchmarked on `main`.

## Milestones

| Milestone | Status | Notes |
|---|---|---|
| Repo bootstrap & architecture | Done | Standalone Blood package + `DESIGN.md` / `PLAN.md` |
| **Slice 0:** `CrashFs` + `DetClock` + chaos scheduler + delta-debugging shrinker + 3 buggy/fixed model pairs (`lock-lease`, `lane-handoff`, `queue-worker`) | Done | `blood check`, `blood lint` (0 findings), `blood test` (10/10 passed), **210k–1.05M timelines/sec** in **~2.1 MB** peak RSS |
| **Slice 1:** Real-repo target adapter (`bsynth target`) driving real external commands/Python scripts inside disposable `TempDir` sandboxes (`defer` cleanup) with virtual clock (`BSYNTH_NOW_MS`), POSIX write/fsync/replace crash shim, 4 real invariants, generic `shrink.blood` delta-debugger, and `gpt-6.3-astra` briefs | Done | Real buggy Python caught & shrunk (`10 -> 2` `NO_CORRUPT_JSON`, `9 -> 4` `SINGLE_OWNER` at exact `100ms` TTL, `6 -> 3` `NO_LOST_RECORDS`), hardened atomic Python survives with `0` violations & `0` leaked temp dirs |
| **Level 2:** Read-only repo crash & concurrency hazard scanner (`bsynth scan --repo PATH [--prove]`) for `.py`/`.ts`/`.tsx`/`.js`/`.blood` detecting 4 hazard classes (`NON_ATOMIC_STATE_WRITE`, `UNLOCKED_RMW`, `RENAME_WITHOUT_FSYNC`, `LEASE_WITHOUT_FENCING`) + shrunk `<= 4`-step `CrashFs`/`DetClock` auto-proofs | Done | `blood check`, `blood lint` (0 findings), `blood test` (**19/19 passed**), 0 false positives on hardened atomic/locked/fenced code, **~784 ms** across 834 files / 397k LOC with `--prove` |
| **Slice 2 / Level 3:** 0.5-second read-only PR chaos guard (`bsynth pr-check`) + isolated self-healing 3-part anti-BS proof-gate orchestrator (`bsynth nightwatch`) + live `gpt-6.3-astra (high)` E2E proof | Done | `blood check`, `blood lint` (0 findings), `blood test` (**28/28 passed**), `pr-check` **7.69–11.40 ms** (`~7.9 MB` RSS, `<500 ms` target), live `gpt-6.3-astra (high)` E2E `nightwatch` run **`VERIFIED_PR_READY`** (`50,000/50,000` fresh chaos timelines in **413.22 ms** + 37/37 real Python unit tests), 10 real-world false positives eliminated (`198 -> 188`), negative-control fake/partial fixes rejected (`REJECTED_FAKE_FIX`) |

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

## Slice 1 Real-Target Chaos Verification (`./bsynth target`, real Python 3 subprocesses)

| Target | Invariants | Result | Shrunk Proof | Deterministic Seed |
|---|---|---|---|---|
| `demo:py-lock-buggy` | all 4 (`no_corrupt_json`, `single_owner`, `no_lost_records`, `clean_exit_or_expected_refusal`) | Caught `NO_CORRUPT_JSON` | `10 -> 2` steps (45 evals) | `0x51a7000000000001` |
| `examples/py_lock_buggy.py` | `single_owner` | Caught `SINGLE_OWNER` | `9 -> 4` steps (exact `100ms` TTL) | `0x51a7000000000001` |
| `examples/py_lock_buggy.py` | `no_lost_records` | Caught `NO_LOST_RECORDS` | `6 -> 3` steps (43 evals) | `0x164e8f7eeef64fa5` |
| `examples/py_lock_fixed.py` | all 4 invariants | **PASS (`0` violations)** | 155 spawns, atomic durable writes | `0x51a7000000000001` |

## Level 2 Repo Hazard Scanner (`./bsynth scan --prove`)

| Target Repo | Files Scanned | Lines Scanned | Elapsed (`--prove`) | Notes |
|---|---:|---:|---:|---|
| `bsynth` (self-scan) | 11 | 7,058 | **9.63 ms** | `examples/py_lock_fixed.py`: **0** findings; `examples/py_lock_buggy.py`: caught `LEASE_WITHOUT_FENCING`, `NON_ATOMIC_STATE_WRITE`, `UNLOCKED_RMW` |
| Large multi-lang automation monorepo (read-only) | 834 | 397,065 | **784.12 ms** | All 4 hazard classes detected; top 15 findings attached with shrunk `2–4`-step deterministic `CrashFs`/`DetClock` proofs + `--json` validated |

## Level 3 PR Chaos Guard & Isolated Nightwatch Verification (`./bsynth`, release `-O3`)

| Command / Scenario | Result | Elapsed | Chaos Verification | Notes |
|---|---|---:|---:|---|
| `bsynth pr-check --prove` (buggy PR with unchanged legacy file) | **FAIL** (exit `1`) | **7.69 ms** | `26 -> 2` steps (`CORRUPTED_LOCK_STATE`) | Caught new `NON_ATOMIC_STATE_WRITE` while ignoring unchanged legacy files (`~7.9 MB` RSS) |
| `bsynth pr-check --prove` (clean hardened PR) | **PASS** (exit `0`) | **11.40 ms** | `0` findings | Strictly read-only diff scan (`~7.9 MB` RSS) |
| `BSYNTH_OFF=1 bsynth pr-check` | **BYPASSED** (exit `0`) | `< 1 ms` | no-op | Instant zero-I/O bypass |
| `bsynth nightwatch --chaos-runs 50000 --gate-cmd ...` (hardened fix) | **VERIFIED_PR_READY** (exit `0`) | **371.01 ms** | **154.33 ms** (`50,000/50,000` PASS, `0` violations) | Isolated local clone/branch, `gpt-6.3-astra (high)` packet, emitted `draft_pr.md` + `fix.patch`, zero base-repo mutation |
| `bsynth nightwatch` negative control (partial fix missing `os.fsync`) | **REJECTED_FAKE_FIX** (exit `1`) | **130.39 ms** | `RENAME_WITHOUT_FSYNC` + chaos violation | Refused to emit `draft_pr.md` or `fix.patch`; base repo untouched |
| **Live E2E `bsynth nightwatch` with `gpt-6.3-astra (high)`** (anonymized real Python module in disposable local clone, `RENAME_WITHOUT_FSYNC`) | **VERIFIED_PR_READY** (exit `0`) | **100.79 s** (incl. live model) | **413.22 ms** (`50,000/50,000` PASS, `0` violations) | Worker added `stream.flush()` + `os.fsync(stream.fileno())` before `os.replace` + parent-dir `os.fsync(dir_fd)`, self-verified via `$BSYNTH_BIN`, passed 37/37 real Python unit tests, emitted PR-ready `draft_pr.md` + `fix.patch`; source repo untouched |

## Quick Verification Commands

```sh
blood check && blood lint && blood test
blood build --release -o ./bsynth
./bsynth replay --model lock-lease-buggy --seed 0x3f80a3e1d904ee28
./bsynth target --demo py-lock-buggy --runs 15 --max-steps 12 --fail-fast
./bsynth target --script examples/py_lock_buggy.py --ops "acquire,write" --invariants "single_owner" --max-steps 12 --seed 0x51a7000000000001 --brief --json
./bsynth target --script examples/py_lock_fixed.py --ops "acquire,write,renew,release" --invariants "no_corrupt_json,single_owner,no_lost_records,clean_exit_or_expected_refusal" --runs 15 --max-steps 14
./bsynth scan --repo . --prove --json
./bsynth pr-check --repo . --base main --head HEAD --prove --json
./bsynth nightwatch --repo /path/to/temp-repo --file path/to/module.py --dry-run --out-dir /tmp/nw-out --json
```
