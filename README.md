<picture>
  <source media="(prefers-color-scheme: dark)" srcset="logo/wordmark-dark.svg">
  <img src="logo/wordmark-light.svg" alt="bsynth" height="56">
</picture>

bsynth finds crash, race, macOS/POSIX lock-file TOCTOU, SQLite durability, deploy-workflow, async UI / stale-response, cross-stack multi-tab/cancelled-commit/non-terminal-SQL/test-hygiene, Pure-Blood systems, and Bicep state-loss bugs in locks, handoffs, queues, infrastructure, and filesystem state paths — written in pure [Blood](https://blood-lang.org). It runs tens of thousands of deterministic chaos timelines from one seed, shrinks any failing run down to a minimal 2–5 step proof, scans multi-million-line polyglot repositories (`.py`/`.ts`/`.tsx`/`.js`/`.jsx`/`.mjs`/`.cjs`/`.mts`/`.cts`/`.vue`/`.sql`/`.bicep`/`.github/workflows/*.yml`/`.go`/`.rs`/`.blood`/`.sh` plus extensionless Python & shell shebang scripts like `config/bin/*`) in sub-second time with SARIF 2.1.0 + shrunk proofs + V01 `ScopeCoverage` + V04 `--handle` redacted `bsafe.handle.HandleEnvelope` receipts + V06 `bsafe.index` context awareness, checks PR diffs from the Git root against a selected Git base, serves offline agent checks over stdio MCP (`bsynth mcp`) in `<1 ms`, and orchestrates multi-fix self-healing sweeps (`bsynth nightwatch --max-fixes N`) gated by 50,000 fresh chaos timelines.

## From failing run to proof

The seven kinds of failure found in 10,000 timelines of the core broken models, at the default seed. Fewer steps are better.

<!-- picture -->
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/proofs-dark.svg">
  <img src="docs/proofs-light.svg" alt="Steps in the failing run, then steps left in the proof. Lock file cut short by a crash: 26 to 2. Two owners of one lock: 25 to 4. Two owners of one lane: 28 to 2. Handoff file cut short by a crash: 15 to 2. Lane left with no owner: 9 to 3. Job record cut short by a crash: 26 to 3. Job applied twice: 25 to 5." width="760">
</picture>
<!-- end picture -->

Each proof came out identical in 100 replays. All eight hardened reference models (`lock-lease`, `lane-handoff`, `queue-worker`, `toctou-race`, `sqlite-wal`, `workflow-deploy`, `vue-async`, `bicep-deploy`) survive 100,000 chaos timelines each with 0 violations (`210k–2.41M` timelines/sec in `~2.1 MiB` RAM).

This is the whole proof for two owners of one lock:

```
1. [t=0ms]   LockAcquire(worker=2)
2. [t=100ms] Tick(+100ms)
3. [t=100ms] LockAcquire(worker=0)
4. [t=100ms] LockWriteProtected(worker=2)  // VIOLATION: DUAL_LOCK_OWNER
```

Worker 2's lease runs out, worker 0 takes the lock, and worker 2 writes anyway.

## Every state of a small protocol (`bsynth exhaustive`)

`hunt` samples random timelines. `bsynth exhaustive` (also `bsynth --exhaustive`) visits **every** reachable state of a small model, breadth-first, and stops at the first broken invariant or deadlock. That failure is always one of the shallowest, so its trace is a shortest one. Most protocol bugs already show up with two or three actors.

| Model | What it proves | States | Transitions | Time |
|---|---|---:|---:|---:|
| `bproxy_fifo` | FIFO order, connection slots conserved, no lost request (3 producers, queue 2, 2 connections, client cancels) | 7,936 | 27,372 | 0.46 ms |
| `bedit_atomic` | external writes survive a swap or rollback, an incomplete rollback exits 5 (2 batches, 1 external writer) | 890 | 1,206 | 0.03 ms |
| `bguard_lock` | no deadlock, no call runs on an old allow (2 callers, 1 policy reloader) | 784 | 864 | 0.02 ms |
| `btest_pool` | memory budget never oversubscribed, no process survives its module (3 workers, forks, timeouts) | 14,504 | 58,392 | 0.76 ms |
| `bpython_worker` | `G_ACTIVE_THREADS` handshake, no use after a Zone B/C reset, no non-atomic refcount race (main thread, 2 workers) | 16,750 | 46,386 | 0.70 ms |

Median of 7 runs, Apple Silicon macOS, release build: 1.95 ms and 4.2 MB peak memory for all five. `--check-bugs` plants 17 known bugs, such as a `stw_leave` that drops the active count, and requires the expected shortest trace for each.

- Each state is packed into one `u64` and compared in full, so two states are never merged by a hash collision.
- A search that reaches `--max-states` (default 250,000, at most 2,000,000) is `INCOMPLETE`: `complete: false`, `ok: false`, exit `1`. It is never reported as a proof.
- Exit `0` means every chosen model held in all its states. Exit `1` means a violation, a deadlock, an incomplete search or, with `--check-bugs`, a missed bug. Exit `2` is a wrong call.
- The JSON report (`bsynth.exhaustive.v1`) has `states_explored`, `transitions`, `max_depth`, `elapsed_ms`, `ok`, `deadlock`, `violation` and `trace[]` (`step`, `actor`, `action`, `state`) per model.
- The models describe the protocols, not the shipped binaries. A proof holds inside the stated bounds. Change the model in `exhaustive_models.blood` when the protocol changes.

## Mega-OSS stress benchmark (`bsynth scan --prove --json`)

Read-only parallel scanning (`PoolTasks`) across 36 hazard classes (11 core polyglot classes: `LEASE_WITHOUT_FENCING`, `LOCK_FILE_RACE`, `NON_ATOMIC_STATE_WRITE`, `UNLOCKED_RMW`, `RENAME_WITHOUT_FSYNC`, `TOCTOU_CHECK_THEN_ACT`, `SQLITE_UNSAFE_TX`, `WORKFLOW_CONCURRENCY_RACE`, `VUE_ASYNC_RACE`, `STALE_ASYNC_RESPONSE`, `BICEP_STATE_HAZARD`; 5 F58 cross-stack detectors: `MULTI_TAB_IDENTITY_RACE`, `CANCELLED_STATE_COMMIT`, `NON_TERMINAL_SQL_UPDATE`, `FLAKY_TIMER_TEST`, `VACUOUS_ASSERTION`; 6 F60 Pure-Blood systems detectors: `BLOOD_PGID_CLEANUP`, `BLOOD_PIPE_DEADLOCK`, `BLOOD_SYMLINK_EXEC_ESCAPE`, `BLOOD_NON_ATOMIC_STATE_WRITE`, `BLOOD_LOOP_FSYNC`, `BLOOD_STALE_INDEX_AFTER_DROP`; and 14 SOTA polyglot, taint/dataflow & lock-lifecycle detectors: `SW_CACHE_LEAK`, `VUE_UNBOUND_LISTENER`, `VUE_UNSAFE_VHTML`, `TS_UNHANDLED_PROMISE`, `PY_CACHE_WATERMARK_RACE`, `PY_SILENT_EXCEPT`, `PY_HTTP_NO_TIMEOUT`, `PY_SQL_FSTRING_INJECT`, `PY_UNGUARDED_BG_TASK`, `SQL_MISSING_WHERE`, `TAINT_CMD_EVAL_INJECTION`, `TAINT_PATH_TRAVERSAL`, `RESOURCE_LEAK_UNRELEASED`, `LOCK_ORDER_INVERSION`) and 10 ecosystems (Python, TypeScript/JS/JSX, Vue SFC, SQL, GitHub Actions, Azure Bicep, Go, Rust, Blood, POSIX Shell + extensionless shebangs) with shrunk `<= 4`-step `CrashFs`/`DetClock` proofs, `source -> step -> sink` dataflow chains, `bsynth explain <RULE_ID>`, and progressive `Explore deeper:` / `follow_ups[]` drill-down (plus GitHub Code Scanning `--sarif` 2.1.0 and V04 `--handle` `HandleEnvelope` receipts):

| Repository | Prod Files | LOC Scanned | Wall Time | Peak RSS | Verified Findings |
|---|---:|---:|---:|---:|---|
| **`microsoft/vscode`** | 10,086 | 3,097,920 | **624 ms** (25.4x faster) | **26.8 MB** | 22 (non-atomic lock/storage/update writes + rename without `fsync`) |
| **`python/cpython`** | 921 | 405,922 | **255 ms** (5.8x faster) | **14.1 MB** | 33 (`importlib` `_write_atomic` missing `fsync`, `logging`/`tarfile`/`mailbox`/`shutil` TOCTOU) |
| **`celery/celery`** | 197 | 50,444 | **32 ms** (4.6x faster) | **5.9 MB** | 1 (`celery/apps/multi.py` `os.makedirs` TOCTOU) |

## Offline MCP server & multi-fix nightwatch

- **Offline stdio MCP (`bsynth mcp`):** zero-network JSON-RPC 2.0 server supporting both NDJSON and `Content-Length` framing (`initialize`, `notifications/initialized`, `ping`, `tools/list`, `tools/call`) with `BSYNTH_OFF=1` fail-open kill switch, `-32700` malformed-JSON recovery, secret-file fencing, and 4 surgical tools (`bsynth_check_file` at **`0.35 ms`** live stdio p50, `bsynth_pr_check`, `bsynth_scan`, `bsynth_replay`).
- **Overnight multi-fix `bsynth nightwatch --max-fixes N`:** clones each target into a disposable isolated worktree, dispatches a minimal proof packet (`gpt-6.3-astra (high)`), enforces a 3-part anti-BS proof gate + syntax check before emitting per-fix `fix-1/`, `fix-2/`, ... (`draft_pr.md` + `fix.patch`, never auto-pushed) plus morning `summary.md` and `summary.json` (`VERIFIED_PR_READY`, `REJECTED_FAKE_FIX`, `SKIPPED`).
- **Verified live E2E (`VERIFIED_PR_READY`):** real Python `RENAME_WITHOUT_FSYNC` module hardened with `flush()` + `os.fsync(fd)` before `os.replace` + parent-dir `os.fsync`, passing **`50,000/50,000`** fresh chaos timelines in **413 ms** (`0` violations) and `37/37` real unit tests.
- **Adversarial torture suite (`bsynth torture-check --all`):** **`35/35 PASS`** across 800k hardened chaos timelines, polyglot matrix, 6/6 adversarial fake fixes rejected, 20 MB binary + symlink-loop hostile repo, 500-call MCP hammer, SARIF escaping, exit-137 batch isolation, 500-legacy-file `pr-check`, 20/20 byte-identical parallel scans (with `elapsed_ms` normalized), real subprocess target cleanup, fixture/eval + ephemeral CI temp redirect noise filtering, audited triage, answers an agent can act on, web stale-async-response detection, branch selection, bounded skip output, committed versus working files, Git arguments, Git-root resolution & `--subdir-only`, repeatable `--files`, extensionless shebang sniffing, V01 `ScopeCoverage`, content-based baseline classification (`new` / `changed_function` / `pre_existing`), `--strict`, `severity` vs `confidence`, strict `# bsynth-ok` auditing, nested receiver parsing, concrete `evidence`, `T1741` macOS/POSIX lock-file race detection, all 5 F58 cross-stack detectors, all 6 F60 Pure-Blood systems detectors, V06 `bsafe.index` context awareness (zero stale misses), V04 `--handle` redacted `HandleEnvelope` receipts, `< 1.0 s` cold scan verification, multiline SQL `WHERE status = ...` guard parsing, all 14 SOTA polyglot/dataflow/lifecycle detectors (with `source -> step -> sink` traces and AB/BA deadlock detection), `pr-check` changed-hunk & target-aware base-revision regression blocking vs pre-existing context separation, `bsynth explain <RULE_ID>` across all 36 rules, real-repo stress regressions (UTF-8 boundary safety, Vue cleanup hooks & inline bindings, interpolated SQL status guards), Stress Test #2 precision & `--base` follow-up threading regressions (dict `.get(...)` vs HTTP clients, Vue `cleanup`/`current`/`++turn` guards, upstream `SELECT ... FOR UPDATE` row locks, `ON CONFLICT DO UPDATE`, parameterized SQL 2nd-arg isolation, SW post-put rollback & Blood multiline strings), and Stress Test #2 recall/proof/CLI consistency regressions (Python `Lock()` constructor tracking regardless of variable name, `UNLOCKED_RMW` through `atomic_write(...)`, `CANCELLED_STATE_COMMIT` requiring explicit post-`await` abort/cancel checks, accurate `--prove` model attribution omitting fabricated proofs for static rules, and `--help`/README `--fail-on` & `CRITICAL` consistency), Go early returns before a late `defer`, shared `RLock()` order, multiline asserts, and the five exhaustive protocol models with their planted bugs.

## Build

```sh
blood build --release -o bsynth    # needs Blood 0.0.28
```

## Use

```sh
./bsynth models                                                       # list all 16 built-in models
./bsynth hunt     --model sqlite-wal-buggy                            # explore 10k timelines; exits 1 on violation
./bsynth replay   --model lock-lease-buggy --seed 0x3f80a3e1d904ee28  # reproduce the shrunk proof deterministically
./bsynth brief    --model lock-lease-buggy --seed 0x3f80a3e1d904ee28  # emit agent-ready fix packet
./bsynth pr-check                                                     # start here: resolves Git root from `.`, checks changed + dirty files
./bsynth pr-check --subdir-only                                       # opt-in: narrow from `.` to the current subdirectory (sets partial coverage)
./bsynth scan     --repo src                                          # explicit subdirectory: stays scoped to `src/`, reports excluded sibling files
./bsynth scan     --files backend/store.py --files config/bin/sync    # scan explicit paths (repeatable; sniffs Python/shell shebangs)
./bsynth scan     --repo /path/to/repo --prove --sarif                # read-only polyglot scan + shrunk proofs (SARIF 2.1.0)
./bsynth scan     --repo . --json --handle                            # emit redacted V04 bsafe.handle.HandleEnvelope JSON receipt for bprep pipelines
./bsynth pr-check --repo . --changed-lines-only --json                # opt-in hunk triage with V01 ScopeCoverage
./bsynth pr-check --repo . --baseline .bsynth-baseline.json           # fail on new & changed_function; add --strict to fail on pre_existing too
./bsynth pr-check --repo . --quiet --nonzero-only                     # crisp CI/agent output (silent on exit 0)
./bsynth pr-check --repo . --verbose                                  # complete skipped-file samples
./bsynth pr-check --repo . --base main --committed-only --prove --sarif    # read committed files at HEAD (BSYNTH_OFF=1 bypasses)
./bsynth mcp                                                          # offline stdio JSON-RPC 2.0 MCP server (<1 ms check_file)
./bsynth exhaustive --model all --json                                # visit every state of 5 protocol models (alias: bsynth --exhaustive)
./bsynth exhaustive --model bpython_worker --check-bugs               # also plant each known bug and print its shortest trace
./bsynth target   --demo py-lock-buggy --runs 15 --fail-fast          # real subprocess chaos testing in TempDir
./bsynth nightwatch --repo /path/to/repo --max-fixes 3 --dry-run --out-dir /tmp/nw
./bsynth explain SW_CACHE_LEAK                                        # plain-English guide, bad/good examples & suppression rules
./bsynth explain --list                                               # list all 36 built-in polyglot & dataflow rules
./bsynth torture-check --all                                          # run the 35 adversarial checks
```

`--json` works across every subcommand except `mcp`. `bsynth COMMAND --help` lists the flags, an example and the exit codes. `scan` and `pr-check` use the current directory when `--repo` is missing.

## PR triage and audited exceptions

**Version 1.8.0**

### F58 cross-stack detectors, F60 Pure-Blood systems detectors, V04 `--handle` & V06 `bsafe.index`

- **F58 regression-backed cross-stack detectors** (zero false positives on clean controls, strict comment & string-literal immunity):
  - `MULTI_TAB_IDENTITY_RACE` — writes identity keys (`user`, `session`, `auth`, `tenant`, `token`, etc.) to `localStorage` or reads cached identity across `await` boundaries without a `storage` event listener, `BroadcastChannel`, or version/tab-token guard in JS/TS/Vue.
  - `CANCELLED_STATE_COMMIT` — commits state (`state = ...`, `setState(...)`, `.value = ...`) after `await` inside a cancellable/effect block (`AbortController`, `onUnmounted`, `useEffect` cleanup, Python `cancel_event`) without checking `signal.aborted` / `cancelled` after the `await`.
  - `NON_TERMINAL_SQL_UPDATE` — SQL `UPDATE ... SET status/state = ...` (in `.sql` files or embedded SQL queries in Python/TS/JS/Go/Rust/Blood) without constraining the prior state (`WHERE ... status IN (...)` / `status = ...` / `status != ...`) or optimistic `version = ...`, risking overwriting terminal states (`completed`, `cancelled`, `failed`, `refunded`).
  - `FLAKY_TIMER_TEST` — real wall-clock `time.sleep(...)` / `asyncio.sleep(...)` / `setTimeout(...)` inside test files (`--include-tests` or single-file check) paired with assertions or polling loops without fake timers (`vi.useFakeTimers`, `monkeypatch`, `freezegun`) or a bounded `deadline`.
  - `VACUOUS_ASSERTION` — tautological test assertions (`assert True`, `assert x == x`, `expect(true).toBe(true)`, `expect(1).toBe(1)`) or empty/pass-only test functions (`def test_...(): pass`, `it('...', () => {})`).
- **F60 Pure-Blood systems detectors** (`.blood` files; `0` hazards on `bsynth` itself):
  - `BLOOD_PGID_CLEANUP` — OS child process spawn (`Process.spawn` / `fork()`) with timeout/cancellation without process-group reaping (`setpgid` + `killpg` / negative PID kill).
  - `BLOOD_PIPE_DEADLOCK` — reading child stdout/stderr pipes after `child.wait()` or draining stdout then stderr sequentially without concurrent drain (`scope { fork { ... } }`, `poll`, or temp file).
  - `BLOOD_SYMLINK_EXEC_ESCAPE` — calling `canonicalize` / `realpath` / `Fs.resolve` on a Python/venv interpreter path (escaping `.venv/bin/python` into the system binary).
  - `BLOOD_NON_ATOMIC_STATE_WRITE` — direct `Fs.write` to persistent state/lock/index/config files without atomic temp-file + `rename` / `Fs.write_atomic` / `Fs.write_durable` (ignoring disposable test fixtures).
  - `BLOOD_LOOP_FSYNC` — calling `fsync` / `sync_all` / `Fs.write` inside a `for`/`while` loop instead of batching or using non-fsync buffered/atomic writes.
  - `BLOOD_STALE_INDEX_AFTER_DROP` — mutating/removing collection elements (`remove` / `swap_remove` / `pop`) during forward-index iteration or reusing a cached index after drop.
- **V04 `--handle` & V06 `bsafe.index`:** Passing `--handle` to `scan` or `pr-check` emits a single-line, integrity-tagged, secret-redacted, home-path-stripped `bsafe.handle.HandleEnvelope` JSON receipt verified by `bsafe.handle.decode_envelope` for `bprep` pipelines. When a `bsafe.index` snapshot/overlay is present under `.bsafe-index`, `.bsafe/index`, or `.git/bsafe-index`, `bsynth` uses it for read-only symbol enrichment and handle `tree_hash` anchoring while always scanning live dirty/staged/committed content with zero stale misses.
- **SOTA Polyglot, Structural Dataflow & Lock-Lifecycle Detectors:**
  - **Vue / TS / JS:** `SW_CACHE_LEAK` (swallowed or un-awaited `cache.delete()`/`caches.delete()` during logout/auth reset), `VUE_UNBOUND_LISTENER` (`addEventListener`/`setInterval`/`ResizeObserver`/`IntersectionObserver`/`MutationObserver` in `<script setup>` or `onMounted` without `onUnmounted`/`onScopeDispose` cleanup), `VUE_UNSAFE_VHTML` (unsanitized dynamic `v-html`/`innerHTML`/`outerHTML`/`dangerouslySetInnerHTML`), `TS_UNHANDLED_PROMISE` (empty `.catch(() => {})` or floating un-awaited async calls), plus `onMounted` async stale-response detection.
  - **Python / Backend / SQL:** `PY_CACHE_WATERMARK_RACE` (reading cache invalidation watermark/version after building response payload), `PY_SILENT_EXCEPT` (broad `except:` / `except Exception: pass` without logging/re-raise/cleanup note), `PY_HTTP_NO_TIMEOUT` (`requests`/`httpx`/`urllib.request.urlopen` missing `timeout=`), `PY_SQL_FSTRING_INJECT` (unsafe f-string/`.format`/`%` SQL interpolation with allowlist/parameterized controls), `PY_UNGUARDED_BG_TASK` (fire-and-forget `asyncio.create_task()` / `executor.submit()`), `SQL_MISSING_WHERE` (unguarded `DELETE FROM` without `WHERE`), and accurate multiline SQL `WHERE ... AND (status = ...)` parsing across triple-quoted strings, `f"""..."""`, and implicit string concatenation.
  - **Taint / Dataflow (`source -> step -> sink`) & Lock Lifecycle:** Intraprocedural and same-file helper taint tracking from untrusted HTTP/route inputs (`request.args`, `req.body`, `route.query`, route params) into SQL, XSS (`v-html`/`innerHTML`), command/eval (`TAINT_CMD_EVAL_INJECTION`), and path traversal (`TAINT_PATH_TRAVERSAL`) sinks, plus `RESOURCE_LEAK_UNRELEASED` (manual lock acquire without `finally`/`defer`/`with`, including a Go `return` above a late `defer mu.Unlock()`) and `LOCK_ORDER_INVERSION` (cross-function AB/BA deadlock cycles; two Go functions that only take `RLock()` are not reported).
  - **Progressive Drill-Down & `bsynth explain <RULE_ID>`:** Every finding emits JSON fields `detail` (text label `why`), minimal scrubbed `snippet` (text label `code`), `dataflow` (text label `flow`, for dataflow/lock-order chains), `suggested_fix` (text label `fix`), and `follow_ups[]` (text label `Explore deeper:`, including `bsynth explain <RULE_ID>`, shell-quoted `bcode read ...`, and `bsynth pr-check --base main`). `pr-check` distinguishes blocking **NEW changed-hunk / base-diff regressions** (`hunk_scope="changed_hunk"`) from non-blocking **untouched pre-existing file context** (`hunk_scope="pre_existing_context"`).

### Git root, explicit `--repo <subdir>`, `--files`, shebangs & V01 coverage

When `scan` or `pr-check` runs with `--repo` omitted or `--repo .` (including `--repo "$PWD"` or an external absolute workspace path) inside a subdirectory of a Git repository (e.g. `cd web && bsynth scan`), `bsynth` resolves the true Git root by default so backend Python/Go/Rust/Blood files and extensionless scripts are never silently skipped; pass `--subdir-only` to narrow intentionally to that subfolder. When you explicitly target a non-`.` subdirectory inside a Git repo (e.g. `bsynth scan --repo src`, `bsynth scan --repo api/`, or `--repo /abs/repo/src` from inside `/abs/repo`), `bsynth` honors that explicit subdirectory target instead of expanding to the full Git root, while accurately counting excluded sibling repo files in `coverage.excluded` and recording `coverage.partial_reason = "explicit subdirectory scope"`. Pass `--files <path,...>` (repeatable) to scan exact files. Extensionless scripts with `#!` shebangs (`#!/usr/bin/env python3`, `#!/usr/bin/python3`, `#!/bin/sh`, `#!/usr/bin/env bash`, etc., such as `config/bin/*`) are sniffed and scanned with the matching Python or Shell detector across `scan`, `pr-check`, and `bsynth mcp`.

Every text report prints exact V01 coverage counts beside `PASS` / `ADVISORY` / `FAIL` (`(scanned=N, excluded=N, omitted=N[, partial=...])`), and `--json` emits canonical `bsafe.coverage.ScopeCoverage` (`coverage.{requested_scope, effective_scope, scanned, excluded, omitted, partial_reason}`) so a partial or zero-file scan never masquerades as a full-repo `PASS`. Use `--quiet` (`-q`) and `--nonzero-only` for crisp agent/CI output.

### Start with existing findings

Run the first command on the revision you accept, from the Git root. Review the report and commit the baseline with the project.

```sh
bsynth scan --repo . --write-baseline .bsynth-baseline.json
bsynth pr-check --base main --fail-on high --baseline .bsynth-baseline.json
bsynth pr-check --base main --baseline .bsynth-baseline.json --strict
```

Both commands accept `--baseline`, `--write-baseline`, and `--strict`. `--write-baseline` stores a schema ID, sorted function-level SHA-256 `fingerprints`, and sorted content-based SHA-256 `content_fingerprints` (normalized file + function + hazard + line context — zero raw paths, names, line numbers, or source values). Matching separates **`new`**, **`changed_function`** (same function + hazard class, altered hazard expression), and **`pre_existing`** (exact normalized content match, resilient to unrelated line shifts). Default baseline mode fails on `new` and `changed_function` while reporting `pre_existing_hazards` / `baselined_count`; `--strict` fails on any finding including `pre_existing`. Missing or invalid baselines exit `2`.

### Severity, confidence, evidence & `T1741` lock-file races

Every finding exposes both `severity` (`CRITICAL`/`HIGH`/`MEDIUM`/`LOW`) and `confidence` (`high`/`medium`/`low`), concrete `evidence` (`target_path`, `lock_path`, `temp_root`, `exception_path`), and an unlink/symlink-safe one-line `suggested_fix` (`O_CREAT|O_EXCL|O_NOFOLLOW`, atomic temp+rename, or `fstat`/`lstat` inode verification). `LOCK_FILE_RACE` (`T1741`) detects macOS/POSIX lock-file TOCTOU exclusive-create races (`if not os.path.exists(lock): open(lock, 'w')`, `O_CREAT` without `O_EXCL`) and `flock` + `unlink` races without inode verification.

Strict suppression auditing validates `# bsynth-ok: <reason>` (and block-scoped `# bsynth-ok-start: <reason>` .. `# bsynth-ok-end`, `//` in C-family languages): reasons must be at least 8 characters, optional `expires:YYYY-MM-DD` / `until:YYYY-MM-DD` dates are checked against UTC today, `CRITICAL` findings can never be suppressed, and rejected/expired suppressions are reported cleanly in `invalid_suppressions`.

### File selection

`scan --repo PATH` accepts a file or directory. Each pruned directory counts once. JSON groups skipped paths by reason in `skipped_reasons`. The scanner handles Node module extensions (`.mjs`, `.cjs`, `.mts`, `.cts`). It checks bare `writeFile` and `rename` calls and skips method declarations and TypeScript signatures. A flush covers earlier writes to the same open handle, including handles declared with a TypeScript type such as `fh: FileHandle` or `fd: number`.

CLI `pr-check` combines the committed diff with staged, unstaged and untracked paths by default at `HEAD`. It reads each working file once. `--include-dirty` makes this explicit. `--committed-only` and other `--head` refs use committed blobs and ignore rules. Text and JSON `warnings` flag excluded dirty work, even when zero files were scanned. A partially staged file gets a warning because the working copy can differ from the index. MCP `bsynth_pr_check` defaults to `include_dirty: true` and `changed_lines_only: false`. Set `include_dirty: false` to check a committed ref.

MCP `bsynth_check_file` takes `path` for one report or `paths` for an ordered `reports` array. The findings limit applies per file. An empty array returns no reports. JSON and MCP include `proof.trace` on the first finding of each class and keep `proof.replay_command` on every proven finding. Nightwatch and MCP apply the same audited exceptions as the CLI.

```json
{"name":"bsynth_check_file","arguments":{"paths":["src/store.mjs","src/queue.ts"],"prove":true}}
```

`pr-check` scans each touched file in full by default. An explicit `--base REF` always wins. Otherwise a different upstream wins. On a feature branch with no upstream or one at `HEAD`, check `branch.<name>.gh-merge-base`, then look for a closer fork among the 30 newest `origin` refs and up to 30 local development or integration refs. Exclude `origin/HEAD` and the feature’s own remote. Compare commit counts in `<ref>..HEAD`. A matching tip can anchor dirty work before the first commit. A descendant cannot serve as the fork. The default (`origin/HEAD`, `origin/main`, `main`, `origin/master`, `master` in order) wins ties. For other ties prefer `origin/main`, `origin/develop`, `origin/dev`, then other remote refs over local ones. Dirty work on the default branch uses `HEAD`. JSON reports the choice in `base` and `base_ref`.

Use `--changed-lines-only` for added or replaced lines only. `--repo` may name a subdirectory: only changed files below it are checked, with paths from the top of the repository. At `HEAD` the default uses working tree line numbers and includes untracked files. `scan`, `pr-check`, MCP and nightwatch accept `# bsynth-ok: guarded by caller flock` or `// bsynth-ok: guarded by caller flock` behind the finding itself or alone on the line above it. A comment behind code never covers the next line, and every hazard line in a function is its own finding. Use the source language’s comment syntax. A trimmed reason needs eight characters. Comments cannot suppress CRITICAL findings. Review `suppressed_count` and `suppressed` in JSON, including when display limits apply.

The header shows the diff that was read: `diff=main...HEAD (+dirty)` by default or `diff=main...HEAD` with `--committed-only`. The `skipped` line shows counts for every reason and up to two short paths per reason within 320 bytes. Use `--verbose` for all saved examples (up to three full paths per reason). JSON always includes the full examples in `skipped_reasons`.

### Severity and exit codes

Each finding has `suggested_fix`: SQL rules show parameterized SQL guidance while language-specific rules emit one-line fixes in the source language. CRITICAL covers dual-owner leases/locks (`LEASE_WITHOUT_FENCING`), AB/BA lock-order deadlocks (`LOCK_ORDER_INVERSION`), SQL string-interpolation injection (`PY_SQL_FSTRING_INJECT`), unguarded `DELETE` without `WHERE` (`SQL_MISSING_WHERE`), and tainted command/eval injection (`TAINT_CMD_EVAL_INJECTION`); CRITICAL findings can never be suppressed. HIGH is a state, lock-file race, async/cancellation race, security, or deploy hazard. MEDIUM is a timing, report or cache file that the next run replaces, silent `except: pass`, or flaky/vacuous test. LOW is a test or fixture that writes its own files. A lock, queue or shared file stays HIGH in a test too. `pr-check` fails from `--fail-on` upward (`high` by default; `critical`, `medium`, `low` and `none` are the others). `scan` exits `1` on any remaining finding. Exit `2` is a wrong call: an unknown or repeated flag, or a path, branch or model that does not exist. The message names it.

The self-scan reports no hazards. Eight intentional writes in the simulated crash models are accepted with a reason, because the torn write is the bug that the model shows.

[Design](DESIGN.md) · [Plan](PLAN.md) · [Status](STATUS.md)

## Local telemetry

`btelemetry` 0.4.0 appends a local JSON line with the tool, a known command
name, project directory name, elapsed time, peak RSS, stdout bytes written
by the CLI, estimated tokens and exit status. It records no arguments or
output content and sends nothing over the network.

The log defaults to `$XDG_CACHE_HOME/bloodtools/telemetry.jsonl` or
`~/.cache/bloodtools/telemetry.jsonl`. Set `BLOODTOOLS_TELEMETRY_FILE` to
choose a file. Set `BLOODTOOLS_TELEMETRY=0` or `BLOODTOOLS_NO_TELEMETRY=1`
to disable recording, including in sensitive project directories.

## License

[MIT](LICENSE).
