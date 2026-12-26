<picture>
  <source media="(prefers-color-scheme: dark)" srcset="logo/wordmark-dark.svg">
  <img src="logo/wordmark-light.svg" alt="bsynth" height="56">
</picture>

bsynth finds crash, race, and timing bugs in locks, handoffs, queues, and filesystem state paths — written in pure [Blood](https://blood-lang.org). It runs tens of thousands of deterministic chaos timelines from one seed, shrinks any failing run down to a minimal 2–5 step proof, scans multi-million-line repositories in sub-second time with attached proofs, guards PR diffs in `<15 ms`, and orchestrates isolated self-healing fixes gated by 50,000 fresh chaos timelines.

## From failing run to proof

The seven kinds of failure found in 10,000 timelines of the core broken models, at the default seed. Fewer steps are better.

<!-- picture -->
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/proofs-dark.svg">
  <img src="docs/proofs-light.svg" alt="Steps in the failing run, then steps left in the proof. Lock file cut short by a crash: 26 to 2. Two owners of one lock: 25 to 4. Two owners of one lane: 28 to 2. Handoff file cut short by a crash: 15 to 2. Lane left with no owner: 9 to 3. Job record cut short by a crash: 26 to 3. Job applied twice: 25 to 5." width="760">
</picture>
<!-- end picture -->

Each proof came out identical in 100 replays. All four hardened reference models (`lock-lease`, `lane-handoff`, `queue-worker`, `toctou-race`) survive 50,000 chaos timelines each with 0 violations (`210k–1.10M` timelines/sec in `~2.1 MiB` RAM).

This is the whole proof for two owners of one lock:

```
1. [t=0ms]   LockAcquire(worker=2)
2. [t=100ms] Tick(+100ms)
3. [t=100ms] LockAcquire(worker=0)
4. [t=100ms] LockWriteProtected(worker=2)  // VIOLATION: DUAL_LOCK_OWNER
```

Worker 2's lease runs out, worker 0 takes the lock, and worker 2 writes anyway.

## Mega-OSS stress benchmark (`bsynth scan --prove --json`)

Read-only parallel scanning (`PoolTasks`) across 5 hazard classes (`LEASE_WITHOUT_FENCING`, `NON_ATOMIC_STATE_WRITE`, `UNLOCKED_RMW`, `RENAME_WITHOUT_FSYNC`, `TOCTOU_CHECK_THEN_ACT`) with shrunk `<= 4`-step `CrashFs`/`DetClock` proofs attached:

| Repository | Prod Files | LOC Scanned | Wall Time | Peak RSS | Verified Findings |
|---|---:|---:|---:|---:|---|
| **`microsoft/vscode`** | 10,086 | 3,097,920 | **624 ms** (25.4x faster) | **26.8 MB** | 22 (non-atomic lock/storage/update writes + rename without `fsync`) |
| **`python/cpython`** | 921 | 405,922 | **255 ms** (5.8x faster) | **14.1 MB** | 33 (`importlib` `_write_atomic` missing `fsync`, `logging`/`tarfile`/`mailbox`/`shutil` TOCTOU) |
| **`celery/celery`** | 197 | 50,444 | **32 ms** (4.6x faster) | **5.9 MB** | 1 (`celery/apps/multi.py` `os.makedirs` TOCTOU) |

## Autonomous `gpt-6.3-astra` proof-gated E2E (`bsynth nightwatch`)

`bsynth nightwatch` clones the target repo into a disposable isolated worktree, dispatches a minimal proof packet to a fix worker (e.g. `gpt-6.3-astra (high)`), and enforces a 3-part anti-BS proof gate before emitting a local `draft_pr.md` + `fix.patch` (never auto-pushed):

- **Verified live E2E (`VERIFIED_PR_READY`):** real Python `RENAME_WITHOUT_FSYNC` module hardened with `flush()` + `os.fsync(fd)` before `os.replace` + parent-dir `os.fsync`, passing **`50,000/50,000`** fresh chaos timelines in **413 ms** (`0` violations) and `37/37` real unit tests.
- **Negative controls (`REJECTED_FAKE_FIX`):** empty diffs, comment-only edits, partial fixes missing `os.fsync`, and destructive function deletions are rejected automatically with zero artifacts emitted.

## Build

```sh
blood build --release -o bsynth    # needs Blood 0.0.23
```

## Use

```sh
./bsynth models                                                       # list all 8 built-in models
./bsynth hunt     --model lock-lease-buggy                            # explore 10k timelines; exits 1 on violation
./bsynth replay   --model lock-lease-buggy --seed 0x3f80a3e1d904ee28  # reproduce the shrunk proof deterministically
./bsynth brief    --model lock-lease-buggy --seed 0x3f80a3e1d904ee28  # emit agent-ready fix packet
./bsynth scan     --repo /path/to/repo --prove --json                 # read-only repo hazard scan + shrunk proofs
./bsynth pr-check --repo . --base main --head HEAD --prove            # <15 ms read-only PR diff chaos guard (BSYNTH_OFF=1 bypasses)
./bsynth target   --demo py-lock-buggy --runs 15 --fail-fast          # real subprocess chaos testing in TempDir
./bsynth nightwatch --repo /path/to/repo --dry-run --out-dir /tmp/nw  # isolated self-healing proof-gate harness
```

`--json` works across every subcommand.

[Design](DESIGN.md) · [Plan](PLAN.md) · [Status](STATUS.md)

## License

[MIT](LICENSE).
