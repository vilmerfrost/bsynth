# bsynth Status

- **Version:** `1.8.0`
- **Toolchain:** Blood `0.0.28`
- **Status** — Builds on `bsafe 0.4.0` and `btelemetry 0.4.0` for `bloodtools v0.7.0`. Adds 5 F58 regression-backed cross-stack detectors (`MULTI_TAB_IDENTITY_RACE`, `CANCELLED_STATE_COMMIT`, `NON_TERMINAL_SQL_UPDATE`, `FLAKY_TIMER_TEST`, `VACUOUS_ASSERTION`), 6 F60 Pure-Blood systems detectors (`BLOOD_PGID_CLEANUP`, `BLOOD_PIPE_DEADLOCK`, `BLOOD_SYMLINK_EXEC_ESCAPE`, `BLOOD_NON_ATOMIC_STATE_WRITE`, `BLOOD_LOOP_FSYNC`, `BLOOD_STALE_INDEX_AFTER_DROP`), 14 SOTA polyglot, structural taint/dataflow & lock-lifecycle detectors (`SW_CACHE_LEAK`, `VUE_UNBOUND_LISTENER`, `VUE_UNSAFE_VHTML`, `TS_UNHANDLED_PROMISE`, `PY_CACHE_WATERMARK_RACE`, `PY_SILENT_EXCEPT`, `PY_HTTP_NO_TIMEOUT`, `PY_SQL_FSTRING_INJECT`, `PY_UNGUARDED_BG_TASK`, `SQL_MISSING_WHERE`, `TAINT_CMD_EVAL_INJECTION`, `TAINT_PATH_TRAVERSAL`, `RESOURCE_LEAK_UNRELEASED`, `LOCK_ORDER_INVERSION`), `bsynth explain <RULE_ID>`, hunk-and-base-scoped `pr-check`, V06 `bsafe.index` context awareness (zero stale misses on live dirty/staged/committed content), and V04 `--handle` redacted `bsafe.handle.HandleEnvelope` JSON receipts for `bprep` pipelines, while preserving Round-2 `L04` explicit subdirectory `--repo` scoping, V01 `ScopeCoverage`, content-based baselines, and `T1741` `LOCK_FILE_RACE`. The 5 unsuppressible `CRITICAL` rules are `LEASE_WITHOUT_FENCING`, `LOCK_ORDER_INVERSION`, `PY_SQL_FSTRING_INJECT`, `SQL_MISSING_WHERE`, and `TAINT_CMD_EVAL_INJECTION` (matching `README.md`, `AGENTS.md`, `CLAUDE.md`, and `bsynth scan --help`). `bsynth exhaustive` proves five small protocol models over every reachable state. The verification gate is `176/176` unit tests and `35/35` torture checks.

### Unreleased: exhaustive explorer and Stress #10 fixes

- **`bsynth exhaustive` (`exhaustive.blood`, `exhaustive_models.blood`):** breadth-first search over every reachable state of `bproxy_fifo`, `bedit_atomic`, `bguard_lock`, `btest_pool` and `bpython_worker`: 40,864 states and 134,220 transitions in about 2 ms (release, Apple Silicon). `--check-bugs` catches 17/17 planted bugs with the expected shortest trace. `bsynth --exhaustive` is an alias.
- **Go locks (`lifecycle_locks.blood`):** `RESOURCE_LEAK_UNRELEASED` reports a `return` that leaves `Lock()` or `RLock()` held above a late `defer`, and names its line. `LOCK_ORDER_INVERSION` ignores pairs that only take `RLock()`.
- **Multiline asserts:** `assert (...)`, `assert!(...)` and `assert(...)` over several lines count as fencing exactly like one-line asserts in Python, Rust and Go. `VACUOUS_ASSERTION` reads them the same way.
- **Gate:** `176/176` unit tests, `35/35` torture checks, `0` lint findings.

### 1.8.0

Built with Blood `0.0.28`, `bsafe` `0.4.0`, and `btelemetry` `0.4.0` for bloodtools `0.7.0`.

- **V04 `--handle` & V06 `bsafe.index` (`index_handle.blood`):** `scan` and `pr-check` accept `--handle` to emit a single-line, SHA-256-tagged, secret-redacted, home-path-stripped `bsafe.handle.HandleEnvelope` JSON receipt verified by `bsafe.handle.decode_envelope`. When a `bsafe.index` snapshot/overlay is available under `.bsafe-index`, `.bsafe/index`, or `.git/bsafe-index`, `bsynth` enriches generic `<module>`/`<shell>`/`<sql>` finding symbol names and anchors handle `tree_hash` while always scanning live dirty/staged/committed content with zero stale misses.
- **F58 regression-backed cross-stack detectors (`f58_detectors.blood`):** Added `MULTI_TAB_IDENTITY_RACE`, `CANCELLED_STATE_COMMIT`, `NON_TERMINAL_SQL_UPDATE` (including `.sql` files and embedded SQL), `FLAKY_TIMER_TEST`, and `VACUOUS_ASSERTION` with zero false positives on clean controls and full comment/string-literal immunity.
- **F60 Pure-Blood systems detectors (`f60_blood.blood`):** Added `BLOOD_PGID_CLEANUP`, `BLOOD_PIPE_DEADLOCK`, `BLOOD_SYMLINK_EXEC_ESCAPE`, `BLOOD_NON_ATOMIC_STATE_WRITE`, `BLOOD_LOOP_FSYNC`, and `BLOOD_STALE_INDEX_AFTER_DROP` for `.blood` files with `0` hazards on `bsynth` itself.
- **SOTA polyglot, dataflow & lock-lifecycle detectors (`sota_web.blood`, `sota_py_sql.blood`, `taint_dataflow.blood`, `lifecycle_locks.blood`, `explain.blood`):** Added 14 SOTA detectors (`SW_CACHE_LEAK`, `VUE_UNBOUND_LISTENER`, `VUE_UNSAFE_VHTML`, `TS_UNHANDLED_PROMISE`, `PY_CACHE_WATERMARK_RACE`, `PY_SILENT_EXCEPT`, `PY_HTTP_NO_TIMEOUT`, `PY_SQL_FSTRING_INJECT`, `PY_UNGUARDED_BG_TASK`, `SQL_MISSING_WHERE`, `TAINT_CMD_EVAL_INJECTION`, `TAINT_PATH_TRAVERSAL`, `RESOURCE_LEAK_UNRELEASED`, `LOCK_ORDER_INVERSION`), `bsynth explain <RULE_ID>`, hunk-and-base-scoped `pr-check`, and `detail`/`snippet`/`dataflow`/`suggested_fix`/`follow_ups` JSON drill-down fields.
- **Torture suites #25–#34 (`torture_v180.blood`, `torture_sota.blood`):** `164/164` unit tests, `34/34` torture checks PASS across macOS `arm64` and Linux `x86_64`, `0` lint findings, `0` self-scan hazards, `< 1.0 s` cold scan verified.

### 1.7.0

Built with Blood `0.0.28`, `bsafe` `0.3.0`, and `btelemetry` `0.3.0` for bloodtools `0.6.9`.

- **Git-root resolution, `--subdir-only`, repeatable `--files`, shebang scanning & V01 `ScopeCoverage` (`F56`, `U02`, `D06`, `V01`):** Invoking `scan` or `pr-check` from a Git subdirectory (e.g. `web/`) resolves the Git root so backend files are never silently skipped. `--subdir-only` explicitly narrows scope and counts excluded repo files in `coverage.excluded` and text output. `--committed-only --files` reads committed blobs from `HEAD`. Extensionless scripts with `#!` Python/shell shebangs (`config/bin/*`) are sniffed and scanned across `scan`, `pr-check`, and MCP. Exact coverage counts always print beside `PASS`/`ADVISORY`/`FAIL` and emit `bsafe.coverage.ScopeCoverage` in JSON.
- **Content-based baselines, `severity` vs `confidence`, strict suppressions & `--strict` (`F57`):** `--baseline` / `--write-baseline` store digest-only `fingerprints` and `content_fingerprints` (including enclosing function context and string-literal-whitespace-preserving normalized line context) separating `new`, `changed_function`, and `pre_existing`. `--strict` fails on pre-existing findings too. Every finding exposes both `severity` and `confidence` (`high`/`medium`/`low`). `# bsynth-ok` strictly validates justification length after stripping `expires:`/`until:` tags, rejects duplicate/conflicting or expired dates, refuses `CRITICAL`, and reports rejected comments in `invalid_suppressions`.
- **Nested receivers, symlink-safe fixes, concrete `evidence` & `T1741` `LOCK_FILE_RACE` (`F59`):** Balanced receiver/argument parsing handles chained calls (e.g. `get_store().path().write_text(d)`), `os.open(lock, O_CREAT|O_WRONLY)` and `flock` + `os.unlink(lock)` extract exact `lock` targets (never `os`), Python `suggested_fix` uses `os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0), 0o600)` + `os.fdopen` + `os.replace`, and every finding attaches structured `evidence`.
- **Torture suites #20–#24:** `24/24` PASS across macOS `arm64` and Boat Linux `x86_64`, `0` lint findings, `0` self-scan hazards.

### 1.6.0

Built with Blood `0.0.28` and `btelemetry` `0.2.0` for bloodtools `0.6.8`.

For a repository baseline, run `bsynth scan --repo . --write-baseline .bsynth-baseline.json` at the Git root. Both `scan` and `pr-check` accept `--baseline FILE` or `--write-baseline FILE`. Save one sorted SHA-256 digest per file, function and hazard class occurrence. Never save source values or line numbers. Match after audited exceptions and before display limits. Report `baselined_count` separately. A new occurrence still counts toward the exit status. Only `diff`, `status` and `ls-files` get `-c core.quotepath=false`.

`scan --repo PATH` accepts a file or directory. Each pruned directory counts once. JSON groups skipped paths by reason in `skipped_reasons`. The scanner handles Node module extensions (`.mjs`, `.cjs`, `.mts`, `.cts`). It checks bare `writeFile` and `rename` calls and skips method declarations and TypeScript signatures. A flush covers earlier writes to the same open handle, including handles declared with a TypeScript type such as `fh: FileHandle` or `fd: number`.

CLI `pr-check` combines the committed diff with staged, unstaged and untracked paths by default at `HEAD`. It reads each working file once. `--include-dirty` makes this explicit. `--committed-only` and other `--head` refs use committed blobs and ignore rules. Text and JSON `warnings` flag excluded dirty work, even when zero files were scanned. A partially staged file gets a warning because the working copy can differ from the index. MCP `bsynth_pr_check` defaults to `include_dirty: true` and `changed_lines_only: false`. Set `include_dirty: false` to check a committed ref.

MCP `bsynth_check_file` takes `path` for one report or `paths` for an ordered `reports` array. The findings limit applies per file. An empty array returns no reports. JSON and MCP include `proof.trace` on the first finding of each class and keep `proof.replay_command` on every proven finding. Nightwatch and MCP apply the same audited exceptions as the CLI.

Branch selection reuses branch settings and resolved commits. Raw marker checks skip string stripping on unrelated lines. Python triple quotes, template URLs and Rust lifetimes preserve code boundaries. Clock and block names alone no longer imply a lock. Git fixtures ignore global exclude lists.

## Milestones

| Milestone | Status | Notes |
|---|---|---|
| Repo bootstrap & architecture | Done | Standalone Blood package + `DESIGN.md` / `PLAN.md` |
| **Slice 0:** `CrashFs` + `DetClock` + chaos scheduler + delta-debugging shrinker + 3 buggy/fixed model pairs (`lock-lease`, `lane-handoff`, `queue-worker`) | Done | `blood check`, `blood lint` (0 findings), `blood test` (10/10 passed), **210k–1.05M timelines/sec** in **~2.1 MB** peak RSS |
| **Slice 1:** Real-repo target adapter (`bsynth target`) driving real external commands/Python scripts inside disposable `TempDir` sandboxes (`defer` cleanup) with virtual clock (`BSYNTH_NOW_MS`), POSIX write/fsync/replace crash shim, 4 real invariants, generic `shrink.blood` delta-debugger, and `gpt-6.3-astra` briefs | Done | Real buggy Python caught & shrunk (`10 -> 2` `NO_CORRUPT_JSON`, `9 -> 4` `SINGLE_OWNER` at exact `100ms` TTL, `6 -> 3` `NO_LOST_RECORDS`), hardened atomic Python survives with `0` violations & `0` leaked temp dirs |
| **Level 2:** Read-only repo crash & concurrency hazard scanner (`bsynth scan --repo PATH [--prove]`) for `.py`/`.ts`/`.tsx`/`.js`/`.blood` detecting 4 hazard classes (`NON_ATOMIC_STATE_WRITE`, `UNLOCKED_RMW`, `RENAME_WITHOUT_FSYNC`, `LEASE_WITHOUT_FENCING`) + shrunk `<= 4`-step `CrashFs`/`DetClock` auto-proofs | Done | `blood check`, `blood lint` (0 findings), `blood test` (**19/19 passed**), 0 false positives on hardened atomic/locked/fenced code, **~784 ms** across 834 files / 397k LOC with `--prove` |
| **Slice 2 / Level 3:** 0.5-second read-only PR chaos guard (`bsynth pr-check`) + isolated self-healing 3-part anti-BS proof-gate orchestrator (`bsynth nightwatch`) + live `gpt-6.3-astra (high)` E2E proof | Done | `blood check`, `blood lint` (0 findings), `blood test` (**28/28 passed**), `pr-check` **7.69–11.40 ms** (`~7.9 MB` RSS, `<500 ms` target), live `gpt-6.3-astra (high)` E2E `nightwatch` run **`VERIFIED_PR_READY`** (`50,000/50,000` fresh chaos timelines in **413.22 ms** + 37/37 real Python unit tests), 10 real-world false positives eliminated (`198 -> 188`), negative-control fake/partial fixes rejected (`REJECTED_FAKE_FIX`) |
| **Mega-OSS Stress Test & Precision Hardening:** `TOCTOU_CHECK_THEN_ACT` detector + `toctou-race` chaos model pair, tightened TS/Node `fs.writeFile`/`fs.writeFileSync`/`fs.promises.writeFile` detector, 8-way `PoolTasks` parallel scanner + bounded reads + raw-text pre-filter + cached proofs, false-positive acid test across `python/cpython`, `microsoft/vscode`, and `celery/celery` | Done | `blood check`, `blood lint` (0 findings), `blood test` (**32/32 passed**); **`microsoft/vscode`** (`10,086` files / `3.10M` LOC) **`15.83 s -> 0.62 s`** (**25.4x** speedup, **26.8 MB** peak RSS, FPs `50 -> 22`); **`python/cpython`** (`921` files / `406k` LOC) **`1.47 s -> 0.25 s`** (**5.8x** speedup, **14.1 MB** peak RSS, FPs `48 -> 33`); **`celery/celery`** (`197` files / `50k` LOC) **`149.5 ms -> 32.4 ms`** (**4.6x** speedup, **5.9 MB** peak RSS) |
| **Final Flagship Polish Pass:** Offline stdio JSON-RPC 2.0 MCP server (`bsynth mcp`, NDJSON + `Content-Length`, 4 tools, `-32700` recovery, `BSYNTH_OFF=1` fail-open), SQLite WAL/durability (`SQLITE_UNSAFE_TX` + `sqlite-wal` chaos pair), Go & Rust hazard detectors, SARIF 2.1.0 (`--sarif` on `scan` & `pr-check`), and multi-fix `nightwatch --max-fixes N` (`fix-1/`, `fix-2/`, `summary.md`, `summary.json`) | Done | `blood check`, `blood lint` (0 findings), `blood test` (**39/39 passed**); live `bsynth mcp` stdio `bsynth_check_file` p50 **`0.35–0.36 ms`** (`<10 ms` target); `sqlite-wal-fixed` **1.20M timelines/sec** (`0` violations across `50k` runs); `0` FPs on hardened SQLite/Go/Rust |
| **Monster Adversarial Torture Suite (`bsynth torture-check --all`):** 10 end-to-end adversarial suites (`torture.blood`, `torture_tests.blood`) + real bug fixes (single-line TOCTOU false negative in TS/Go/Rust, SQL pragma prose FP filter, post-fix syntax-error anti-BS gate, symlink-loop/depth/NUL-binary guards, secret-fenced MCP paths & snippet redaction, git quoted-path unescaping, total deterministic parallel sort) | Done | `blood check`, `blood lint` (0 findings), `blood test` (**49/49 passed**), `./bsynth torture-check --all` **`10/10 PASS`** in **14.36 s** (`4.49 MB` peak footprint), **500,000** fresh hardened chaos timelines (`0` violations), **500** rapid MCP calls (`0.04 ms` in-process p50, `0` crashes, `0` secret leaks), **20/20** byte-identical 8-way parallel scans (with `elapsed_ms` normalized) |
| **GitHub Actions, Vue SFC & Azure Bicep Expansion:** `.github/workflows/*.yml`/`*.yaml` (`WORKFLOW_CONCURRENCY_RACE` + inline `run:` non-atomic writes), `.vue` (`<script>`/`<script setup>` exact-line extraction + `VUE_ASYNC_RACE`), and `.bicep` (`BICEP_STATE_HAZARD` for `mode: 'Complete'`, disabled/missing KeyVault/Storage/SQL/Cosmos durability, and non-idempotent `deploymentScripts`) + 3 new chaos model pairs (`workflow-deploy`, `vue-async`, `bicep-deploy`) | Done | `blood check`, `blood lint` (0 findings), `blood test` (**53/53 passed**), `./bsynth torture-check --all` **`10/10 PASS`** in **14.13 s** (`3.97 MB` peak footprint), **800,000** fresh hardened chaos timelines (`0` violations), **16** polyglot files (**26** real hazards caught across all **9** classes, `0` FPs on hardened & read-only CI files) |
| **Fixture/Eval & Ephemeral CI Redirect Precision Pass:** Expanded default test/fixture exclusions (`*_fixture.*`, `*_fixtures.*`, `**/fixtures/**`, `**/evals/**`, `**/*-evals/**`, `**/testdata/**`, `**/__mocks__/**`, `test_*`, `canary_*`/`*_canary_*`, `selftest_*`) when `--include-tests` is unset; ignored single-runner ephemeral CI redirects (`/tmp/...`, `/var/tmp/...`, `/dev/shm/...`, `$RUNNER_TEMP/...`, `${{ runner.temp }}/...`, `$TMPDIR/...`, `$GITHUB_OUTPUT`/`$GITHUB_ENV`/`$GITHUB_STEP_SUMMARY`/`$GITHUB_PATH`) for workflow `NON_ATOMIC_STATE_WRITE` while keeping durable workspace overwrites and `WORKFLOW_CONCURRENCY_RACE` | Done | `blood check`, `blood lint` (0 findings), `blood test` (**55/55 passed**), `./bsynth torture-check --all` **`11/11 PASS`** in **12.60 s** (`3.84 MB` peak footprint); **`-61`** real-world false alarms eliminated across 3 anonymized production polyglot monorepos (`238 -> 177`) with **`0`** real bugs dropped |
| **v1.5:** faster scan, severities, one-line fixes, skip reasons, one help page per command | Done | `69/69` tests, `14/14` torture checks, `0` lint findings, `0` hazards in the self-scan |
| **v1.8.0 (SOTA):** F58 cross-stack + F60 Pure-Blood + 14 SOTA polyglot/dataflow/lock-lifecycle detectors, `bsynth explain`, hunk-scoped `pr-check`, V04 `--handle` & V06 `bsafe.index` | Done | `164/164` tests, `34/34` torture checks, `0` lint findings, `0` hazards in the self-scan |

## v1.5 Summary

Median, same input, Apple Silicon macOS, the previous release compared with `1.5.0`:

| Workload | Time | Peak memory |
|---|---|---|
| `scan`, Python standard library | 131.9 → 73.2 ms | 15.9 → 15.5 MiB |
| the same with `--include-tests --prove` | 906.7 → 253.6 ms | 25.9 → 24.5 MiB |
| `scan` of this repository | 30.4 → 19.9 ms | 5.3 → 5.4 MiB |

- The old and the new version find the same places in five code bases. 57 of 96 findings with `--include-tests` moved to LOW, all of them in test files.
- `pr-check --fail-on high` no longer fails on MEDIUM findings. Use `--fail-on medium` for the old gate.
- `scan` and `pr-check` now exit `2`, not `1`, when they cannot read the repository or a branch does not exist.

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
| `toctou-race-buggy` | 10,000 | **1,097,303/sec** | 9.11 ms | 8,279 | `11 -> 4` (`TOCTOU_RACE`) | `0x51a7000000000001` (`TOCTOU_RACE`) |
| `toctou-race-fixed` | 50,000 | **610,650/sec** | 81.87 ms | **0** | PASS (`560,082` ENOENT/O_EXCL-safe ops) | — |
| `sqlite-wal-buggy` | 10,000 | **1,485,598/sec** | 6.73 ms | 9,463 | `20 -> 3` (`SQLITE_WRITE_DEADLOCK`) / `<= 3` (`SQLITE_WAL_CORRUPTION`) | `0x51a7000000000001` (`SQLITE_WRITE_DEADLOCK`), `0x7ec32a8c4b86278e` (`SQLITE_WAL_CORRUPTION`) |
| `sqlite-wal-fixed` | 50,000 | **1,203,013/sec** | 41.56 ms | **0** | PASS (`48,817` durable WAL commits/checkpoints) | — |
| `workflow-deploy-buggy` | 10,000 | **1,507,442/sec** | 6.63 ms | 9,575 | `7 -> 3` (`TORN_DEPLOY_STATE`) / `CONCURRENT_DEPLOY_COLLISION` | `0x51a7000000000001` (`TORN_DEPLOY_STATE`), `0x164e8f7eeef64fa5` (`CONCURRENT_DEPLOY_COLLISION`) |
| `workflow-deploy-fixed` | 50,000 | **1,407,614/sec** | 35.52 ms | **0** | PASS (`71,526` serialized deploys) | — |
| `vue-async-buggy` | 10,000 | **2,215,923/sec** | 4.51 ms | 9,857 | `2 -> 2` (`DOUBLE_SUBMIT_MUTATION`) / `<= 4` (`STALE_ASYNC_OVERWRITE`) | `0x51a7000000000001` (`DOUBLE_SUBMIT_MUTATION`), `0x528c951805ac7532` (`STALE_ASYNC_OVERWRITE`) |
| `vue-async-fixed` | 50,000 | **1,671,223/sec** | 29.91 ms | **0** | PASS (`283,309` fenced fetches/submits) | — |
| `bicep-deploy-buggy` | 10,000 | **2,411,115/sec** | 4.14 ms | 10,000 | `3 -> 2` (`NON_IDEMPOTENT_SCRIPT_CORRUPTION`) / `COMPLETE_MODE_RESOURCE_WIPE` / `UNRECOVERABLE_STATE_PURGE` | `0x51a7000000000001`, `0x164e8f7eeef64fa5`, `0xf99b31a17e5d5e8b` |
| `bicep-deploy-fixed` | 50,000 | **1,112,724/sec** | 44.93 ms | **0** | PASS (`1,759,845` incremental durable ops) | — |

## Slice 1 Real-Target Chaos Verification (`./bsynth target`, real Python 3 subprocesses)

| Target | Invariants | Result | Shrunk Proof | Deterministic Seed |
|---|---|---|---|---|
| `demo:py-lock-buggy` | all 4 (`no_corrupt_json`, `single_owner`, `no_lost_records`, `clean_exit_or_expected_refusal`) | Caught `NO_CORRUPT_JSON` | `10 -> 2` steps (45 evals) | `0x51a7000000000001` |
| `examples/py_lock_buggy.py` | `single_owner` | Caught `SINGLE_OWNER` | `9 -> 4` steps (exact `100ms` TTL) | `0x51a7000000000001` |
| `examples/py_lock_buggy.py` | `no_lost_records` | Caught `NO_LOST_RECORDS` | `6 -> 3` steps (43 evals) | `0x164e8f7eeef64fa5` |
| `examples/py_lock_fixed.py` | all 4 invariants | **PASS (`0` violations)** | 155 spawns, atomic durable writes | `0x51a7000000000001` |

## Mega-OSS Stress Benchmark & False-Positive Acid Test (`./bsynth scan --prove --json`, release `-O3`)

Measured with `/usr/bin/time -l` on disposable `--depth=1` clones of upstream `main` (deleted immediately after benchmarking):

| Repository | Prod Files | LOC Scanned | Before Time | After Time | Speedup | Peak RSS | Findings (Before -> After) | Verified Real-World Hazards |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| **`microsoft/vscode`** | 10,086 | 3,097,920 | 15,832.18 ms | **624.14 ms** | **25.4x** | **26.8 MB** | `50 -> 22` (-28 FPs) | 20 `NON_ATOMIC_STATE_WRITE` (e.g. `lockFile.ts`, `extHostStoragePaths.ts`, `storageMain.ts`, `updateService.darwin.ts`, `electron-main/main.ts`) + 2 `RENAME_WITHOUT_FSYNC` (`agentConfigurationService.ts`, `safeFileWriteUtils.ts`) |
| **`python/cpython`** | 921 | 405,922 | 1,467.29 ms | **254.90 ms** | **5.8x** | **14.1 MB** | `48 -> 33` (-16 FPs, +1 real) | `Lib/importlib/_bootstrap_external.py:_write_atomic` (`RENAME_WITHOUT_FSYNC`), `Lib/logging/handlers.py` (`rotate`/`doRollover`), `Lib/tarfile.py:makelink_with_filter`, `Lib/mailbox.py:__init__`, `Lib/shutil.py:_make_tarball` (`TOCTOU_CHECK_THEN_ACT`) |
| **`celery/celery`** | 197 | 50,444 | 149.48 ms | **32.39 ms** | **4.6x** | **5.9 MB** | `1 -> 1` (test FP -> real prod) | `celery/apps/multi.py:_setdefaultopt` (`if dir_path and not os.path.exists(dir_path): os.makedirs(dir_path)` `TOCTOU_CHECK_THEN_ACT`) |

**Key Precision & Scale Hardening Fixes:**
- **False positives eliminated (45 across the 3 repos):** test/smoke/doc/mock/fixture/bench/build-script exclusions (while strictly preserving `workbench/`), in-memory `io.StringIO`/`BytesIO` & CLI `sys.stdout` `json.dump` filtering, static HTML/`.cpuprofile` dump exclusions, `bkfile.open` & non-filesystem `.open()` (e.g. GUI `self.flist.open`) exclusions, JS/TS Node `fs` receiver tightening (`fs.writeFile`/`fs.writeFileSync`/`fs.promises.writeFile`), object-literal adapter & RPC `switch/case` exclusions for `RENAME_WITHOUT_FSYNC`, and `try/catch` / `try/except` TOCTOU guards.
- **Scale bottlenecks eliminated:** 8-way `std.tasks.PoolTasks` strided parallel scanning, 1.5 MiB bounded reads (`Fs.read_regular_bounded`), zero-allocation newline counting, minified-bundle skipping, sound raw-text trigger pre-filter before function-block parsing, and per-class cached `--prove` templates (`<= 4`-step shrunk `CrashFs`/`DetClock` proofs).

## Level 2 Repo Hazard Scanner (`./bsynth scan --prove`)

| Target Repo | Files Scanned | Lines Scanned | Elapsed (`--prove`) | Notes |
|---|---:|---:|---:|---|
| `bsynth` (self-scan) | 11 | 7,058 | **9.63 ms** | `examples/py_lock_fixed.py`: **0** findings; `examples/py_lock_buggy.py`: caught `LEASE_WITHOUT_FENCING`, `NON_ATOMIC_STATE_WRITE`, `UNLOCKED_RMW` |
| Private polyglot app monorepo A (Py/Vue/GHA, read-only) | 775 (`-1`) | 135,105 | **106.09 ms** | Findings `19 -> 13` (**`-6` FPs**: 4 ephemeral `/tmp` & `$RUNNER_TEMP` CI redirects + 2 `test_runs` harnesses); preserved `2` `WORKFLOW_CONCURRENCY_RACE`, `5` `VUE_ASYNC_RACE`, `6` real durable writes |
| Private cloud/web monorepo B (Bicep/Vue/Node/GHA, read-only) | 640 (`-1`) | 143,542 | **37.08 ms** | Findings `12 -> 12` (**`0` real bugs dropped**): preserved `4` `BICEP_STATE_HAZARD`, `1` `WORKFLOW_CONCURRENCY_RACE`, `2` `VUE_ASYNC_RACE`, `5` real durable writes (incl. `> deployment.json`) |
| Large multi-lang automation monorepo C (Py/TS/Go, read-only) | 844 (`-50`) | 404,511 | **317.17 ms** | Findings `207 -> 152` (**`-55` FPs**: evals, `*_fixture.py`, canary/selftest harnesses excluded by default); preserved all `4` CRITICAL `LEASE_WITHOUT_FENCING` + real prod hazards |

## Level 3 PR Chaos Guard & Isolated Nightwatch Verification (`./bsynth`, release `-O3`)

| Command / Scenario | Result | Elapsed | Chaos Verification | Notes |
|---|---|---:|---:|---|
| `bsynth pr-check --prove` (buggy PR with unchanged legacy file) | **FAIL** (exit `1`) | **7.69 ms** | `26 -> 2` steps (`CORRUPTED_LOCK_STATE`) | Caught new `NON_ATOMIC_STATE_WRITE` while ignoring unchanged legacy files (`~7.9 MB` RSS) |
| `bsynth pr-check --prove` (clean hardened PR) | **PASS** (exit `0`) | **11.40 ms** | `0` findings | Strictly read-only diff scan (`~7.9 MB` RSS) |
| `BSYNTH_OFF=1 bsynth pr-check` | **BYPASSED** (exit `0`) | `< 1 ms` | no-op | Instant zero-I/O bypass |
| `bsynth nightwatch --chaos-runs 50000 --gate-cmd ...` (hardened fix) | **VERIFIED_PR_READY** (exit `0`) | **371.01 ms** | **154.33 ms** (`50,000/50,000` PASS, `0` violations) | Isolated local clone/branch, `gpt-6.3-astra (high)` packet, emitted `draft_pr.md` + `fix.patch`, zero base-repo mutation |
| `bsynth nightwatch` negative control (partial fix missing `os.fsync`) | **REJECTED_FAKE_FIX** (exit `1`) | **130.39 ms** | `RENAME_WITHOUT_FSYNC` + chaos violation | Refused to emit `draft_pr.md` or `fix.patch`; base repo untouched |
| **Live E2E `bsynth nightwatch` with `gpt-6.3-astra (high)`** (anonymized real Python module in disposable local clone, `RENAME_WITHOUT_FSYNC`) | **VERIFIED_PR_READY** (exit `0`) | **100.79 s** (incl. live model) | **413.22 ms** (`50,000/50,000` PASS, `0` violations) | Worker added `stream.flush()` + `os.fsync(stream.fileno())` before `os.replace` + parent-dir `os.fsync(dir_fd)`, self-verified via `$BSYNTH_BIN`, passed 37/37 real Python unit tests, emitted PR-ready `draft_pr.md` + `fix.patch`; source repo untouched |

## Monster Adversarial Torture Suite (`./bsynth torture-check --all`, release `-O3`)

Historical measurements for suites 1–11 with `/usr/bin/time -l ./bsynth torture-check --all` (**`11/11 PASS`**, **12.60 s** total, **3.84 MB** peak memory footprint):

| # | Suite | Elapsed | Verified Outcome |
|---:|---|---:|---|
| 1 | `torture_1_chaos_determinism_100x` | 1,112.23 ms | 8 buggy models `100/100` deterministic & shrunk `<= 5` steps; 8 hardened models **800,000** timelines / `0` violations |
| 2 | `torture_2_polyglot_hazard_matrix` | 132.94 ms | 16 polyglot files (Py/TS/Go/Rust/Blood+SQLite/GHA/Vue/Bicep): all 26 buggy hazards caught across all 9 classes, `0` FPs on hardened files |
| 3 | `torture_3_anti_bs_fake_fix_gauntlet` | 885.29 ms | `6/6` adversarial fake fixes rejected (comment-only, gutted fn, post-rename fsync, dummy fn, syntax error, failing gate), `0` PRs, `0` base mutations |
| 4 | `torture_4_hostile_repo_20mb_binary_bad_utf8_symlinks` | 85.28 ms | `20 MB` NUL binary + 4 bad-UTF8 + broken symlink + symlink loop + `500 KB` minified JS + 24-deep dirs: `scan=0.66 ms`, `pr-check=10.69 ms`, `check_file=0.09 ms`, `0` crashes |
| 5 | `torture_5_mcp_500_call_hammer_and_fail_open` | 135.07 ms | `500` rapid MCP calls (NDJSON + `Content-Length`, malformed `-32700`, huge headers, secret-fenced `.env` + inline secret redaction, `BSYNTH_OFF=1`): `0` crashes, `0` secret leaks, `check_file p50=0.03 ms` (live stdio pipe `p50=0.35–0.36 ms`) |
| 6 | `torture_6_sarif_schema_and_escaping` | 107.94 ms | `scan --sarif` & `pr-check --sarif` valid SARIF 2.1.0 across spaces, unicode, quotes & backslashes with embedded shrunk proofs |
| 7 | `torture_7_nightwatch_batch_partial_failure_isolation` | 624.98 ms | `--max-fixes 4` (ok, fake, exit-137 `100 KB` stderr bomb, ok): `2 VERIFIED_PR_READY` + `2 REJECTED_FAKE_FIX`, valid `summary.md`/`summary.json`, `0` leaked temp dirs, `0` base mutations |
| 8 | `torture_8_pr_check_scale_and_dirty_edge_cases` | 255.16 ms | `500` unchanged legacy files ignored: committed PR diff `4.63 ms` (1 file), dirty edge cases (staged/renamed/deleted/untracked) `14.20 ms` (4 files), `BSYNTH_OFF=1` verified |
| 9 | `torture_9_parallel_scanner_determinism` | 1,685.42 ms | `20/20` byte-identical 8-way parallel `scan --prove --json` runs across 200 polyglot files (29 hazards, with `elapsed_ms` normalized to `0.0`) |
| 10 | `torture_10_real_target_crash_fs_and_temp_cleanup` | 7,472.59 ms | `py_lock_buggy` shrunk `8 -> 3` steps & replayed 100%; `py_lock_fixed` `0` violations (49 spawns); `0` leaked temp dirs |
| 11 | `torture_11_fixture_and_ephemeral_ci_noise_filter` | 105.94 ms | `0` FPs on `*_fixture`/`_fixtures`/`fixtures/`/`evals/`/`testdata/`/`__mocks__/`/`canary` + CI `/tmp/`, `$RUNNER_TEMP/`, `${{ runner.temp }}`, `$GITHUB_OUTPUT`/`$GITHUB_ENV`/`$GITHUB_STEP_SUMMARY`; all 6 real hazards (`store.py`, `WORKFLOW_CONCURRENCY_RACE`, durable `deploy.sh >`, `VUE_ASYNC_RACE`, `BICEP_STATE_HAZARD`, `LEASE_WITHOUT_FENCING`) caught |

## Quick Verification Commands

```sh
blood check && blood lint && blood test
blood build --release -o ./bsynth
./bsynth torture-check --all
./bsynth exhaustive --model all --check-bugs
./bsynth replay --model lock-lease-buggy --seed 0x3f80a3e1d904ee28
./bsynth target --demo py-lock-buggy --runs 15 --max-steps 12 --fail-fast
./bsynth scan --repo . --prove --sarif
./bsynth pr-check --repo . --base main --head HEAD --prove --sarif
./bsynth mcp
./bsynth nightwatch --repo /path/to/temp-repo --max-fixes 3 --dry-run --out-dir /tmp/nw-out --json
```
