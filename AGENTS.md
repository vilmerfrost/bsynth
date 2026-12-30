# AGENTS.md — `bsynth`

## Rule #1 — ALWAYS Run `blood guide` First
Before writing or editing Blood code, run:
- `blood guide` (core syntax, 5 laws, workflow)
- `blood guide std` (typed stdlib signatures)
- `blood guide packages`, `blood guide ffi`, `blood guide list` (all 16 compiler topics)

Never guess Rust, Zig, or Go syntax.

## Engineering Skill
Read `../bloodtools/skills/blood-engineering/SKILL.md` (or [bloodtools.bloodpkgs.org/docs/](https://bloodtools.bloodpkgs.org/docs/)) for the full Blood `0.0.28` engineering laws and shipping gate.

## Blood `0.0.28` Hard Laws
- Keep new or edited functions `<= 450` lines with minimal `needs` (convention; only `btest`'s torture suite checks it mechanically, at `<= 500` lines for `fn`/`pub fn` in its own top-level files; prevents cold `--release` OOM).
- Keep `provide { std.sys.Host }` strictly in `main.blood` and `test` blocks — never inside exported library functions.
- Run `blood check && blood lint && blood test` (`0` lint findings) after edits (auto-syncs disk).

## Dogfood Local `bloodtools` (Already on `PATH`)
- `bbrain index --db /tmp/bsynth.bbrain.db --repo . --json` then `bbrain query --db /tmp/bsynth.bbrain.db "<symbol or concept>" --json` for `< 5 ms` navigation (`bbrain` expands `~/` via `$HOME` and auto-creates parent dirs)
- `bcomp run -- blood test` to compress verbose test/build output before reading it (compresses by default even in non-TTY agent shells; `--raw`/`--verbatim` for raw; `--boundary tool-result` still supported)
- `bsynth scan --repo . --json` to dogfood static + chaos hazard checks on `bsynth` itself before commit
- `bdiff-live claim-check --files <paths> --repo . --json` when checking parallel worktrees
- `bloodtools doctor` to verify toolchain and installed suite health

## Repo-Specific Notes (`bsynth`)
- Run `./bsynth torture-check --all --json` (`24/24` torture checks) after scanner, chaos-engine, shrinker, SARIF, or MCP edits.
- Preserve deterministic seed replay (`--seed`), SARIF 2.1.0 schema compliance (`--sarif`), sub-millisecond MCP `check_file` latency, `bsynth scan` exiting `1` on any remaining hazard (including `LOW`), and `BSYNTH_OFF=1` scoping (`pr-check`, `nightwatch`, MCP only; does NOT stop `scan`).
- Never touch `logo/` or `LICENSE`. Stay 100% public-repo safe: zero personal local paths, private IPs, client names, or secrets.

`run_single_attempt` starts with a rejected Nightwatch report and records each gate as it runs. Keep early exits accurate for dry runs, failed fixers, empty patches and failed verification.

### PR triage and audited exceptions

`pr-check` scans each touched file in full by default. An explicit `--base REF` always wins. Otherwise a different upstream wins. On a feature branch with no upstream or one at `HEAD`, check `branch.<name>.gh-merge-base`, then look for a closer fork among the 30 newest `origin` refs and up to 30 local development or integration refs. Exclude `origin/HEAD` and the feature’s own remote. Compare commit counts in `<ref>..HEAD`. A matching tip can anchor dirty work before the first commit. A descendant cannot serve as the fork. The default (`origin/HEAD`, `origin/main`, `main`, `origin/master`, `master` in order) wins ties. For other ties prefer `origin/main`, `origin/develop`, `origin/dev`, then other remote refs over local ones. Dirty work on the default branch uses `HEAD`. JSON reports the choice in `base` and `base_ref`.

`scan --repo PATH` accepts a file or directory. Each pruned directory counts once. JSON groups skipped paths by reason in `skipped_reasons`. The scanner handles Node module extensions (`.mjs`, `.cjs`, `.mts`, `.cts`). It checks bare `writeFile` and `rename` calls and skips method declarations and TypeScript signatures. A flush covers earlier writes to the same open handle, including handles declared with a TypeScript type such as `fh: FileHandle` or `fd: number`.

CLI `pr-check` combines the committed diff with staged, unstaged and untracked paths by default at `HEAD`. It reads each working file once. `--include-dirty` makes this explicit. `--committed-only` and other `--head` refs use committed blobs and ignore rules. Text and JSON `warnings` flag excluded dirty work, even when zero files were scanned. A partially staged file gets a warning because the working copy can differ from the index. MCP `bsynth_pr_check` defaults to `include_dirty: true` and `changed_lines_only: false`. Set `include_dirty: false` to check a committed ref.

MCP `bsynth_check_file` takes `path` for one report or `paths` for an ordered `reports` array. The findings limit applies per file. An empty array returns no reports. JSON and MCP include `proof.trace` on the first finding of each class and keep `proof.replay_command` on every proven finding. Nightwatch and MCP apply the same audited exceptions as the CLI.

Use `--changed-lines-only` for added or replaced lines only. When `--repo` is omitted, `.` (or `$PWD` / an external absolute workspace path) inside a subdirectory of a Git repository (such as `cd web && bsynth scan`), `scan` and `pr-check` resolve the true Git root by default so backend/sibling files are never silently dropped; pass `--subdir-only` to narrow intentionally. When `--repo <subdir>` explicitly names a non-`.` subdirectory inside a Git repo (e.g. `bsynth scan --repo src` or `--repo api/`), `scan` and `pr-check` honor that explicit subdirectory target while counting excluded sibling repo files in `coverage.excluded` and recording `coverage.partial_reason = "explicit subdirectory scope"`. Pass repeatable `--files <path,...>` to check specific files cleanly. Extensionless scripts with `#!` shebangs (`#!/usr/bin/env python3`, `#!/usr/bin/python3`, `#!/bin/sh`, `#!/usr/bin/env bash`) are sniffed and scanned with the matching detector. Always emit `bsafe.coverage.ScopeCoverage` in `--json` and print exact `(scanned=N, excluded=N, omitted=N)` counts beside `PASS`/`ADVISORY`/`FAIL` in text output. `--quiet` (`-q`) and `--nonzero-only` provide crisp CI/agent output. At `HEAD` the default uses working tree line numbers and includes untracked files. `scan`, `pr-check`, MCP and nightwatch accept `# bsynth-ok: <reason>` (`//` in C-family languages, plus block-scoped `# bsynth-ok-start: <reason>` .. `# bsynth-ok-end`). A comment behind code never covers the next line, and every hazard line in a function is its own finding. Reasons need at least 8 characters, optional `expires:YYYY-MM-DD` / `until:YYYY-MM-DD` dates are enforced, and `CRITICAL` findings can never be suppressed. Review `suppressed` and `invalid_suppressions` in JSON.

The `skipped` line shows counts for every reason and up to two short paths per reason within 320 bytes. Use `--verbose` for all saved examples (up to three full paths per reason). JSON always includes the full examples in `skipped_reasons`.

For a repository baseline, run `bsynth scan --repo . --write-baseline .bsynth-baseline.json` at the Git root. Both `scan` and `pr-check` accept `--baseline FILE`, `--write-baseline FILE`, and `--strict`. Save sorted SHA-256 `fingerprints` (file + function + hazard) and `content_fingerprints` (adding normalized line context) without raw paths, names, line numbers, or source values. Matching separates `new`, `changed_function`, and `pre_existing` hazards; default baseline mode fails on `new` and `changed_function` while reporting `pre_existing_hazards` / `baselined_count`, whereas `--strict` fails on any finding including `pre_existing`. Only `diff`, `status` and `ls-files` get `-c core.quotepath=false`.

### Severity, confidence, evidence & `T1741` lock-file races

Each finding exposes both `severity` and `confidence` (`high`/`medium`/`low`), concrete `evidence` (`target_path`, `lock_path`, `temp_root`, `exception_path`), and an unlink/symlink-safe one-line `suggested_fix` (`O_CREAT|O_EXCL|O_NOFOLLOW`, atomic temp+rename, or `fstat`/`lstat` inode verification). `LOCK_FILE_RACE` (`T1741`) catches macOS/POSIX lock-file TOCTOU exclusive-create races (`if not os.path.exists(lock): open(lock, 'w')`, `O_CREAT` without `O_EXCL`) and `flock` + `unlink` races without inode verification. CRITICAL is a lease or lock with two owners. HIGH is a state, lock-file race, or deploy hazard. MEDIUM is a timing, report or cache file that the next run replaces. LOW is a test or fixture that writes its own files. A lock, queue or shared file stays HIGH in a test too. `pr-check` fails from `--fail-on` upward (`high` by default; `critical`, `medium`, `low` and `none` are the others). `scan` exits `1` on any remaining finding. Exit `2` is a wrong call: an unknown or repeated flag, or a path, branch or model that does not exist. The message names it.

Torture #14 checks these answers: skip reasons, the `(+dirty)` label, severities, fixes and named errors. Torture #15 checks `STALE_ASYNC_RESPONSE` across `.vue`/`.ts`/`.tsx`/`.js`/`.jsx` (zero FPs on `AbortController`/`onCleanup`/`onWatcherCleanup`/monotonic `seq`/`cancelled` guards) and smart default `--base` auto-detection. Torture #16 checks an untracked feature branch above 20 noisy commits, explicit overrides and compact versus verbose output. Torture #17 checks source selection, syntax, MCP batches, proof sharing and audited exceptions. Torture #18 checks dirty files, warnings and Git arguments. Torture #19 checks baseline privacy, duplicate occurrences, line shifts and exit codes. Torture #20 checks Git-root resolution from `web/`, `--subdir-only`, repeatable `--files`, `--quiet` and `--nonzero-only`. Torture #21 checks extensionless Python & POSIX shell shebang sniffing (`config/bin/*`). Torture #22 checks canonical V01 `bsafe.coverage.ScopeCoverage` in JSON and beside `PASS`. Torture #23 checks `new`/`changed_function`/`pre_existing` baseline separation, `--strict`, `severity` vs `confidence` and strict `# bsynth-ok` validation (`invalid_suppressions`, expired dates). Torture #24 checks nested receiver parsing, concrete `evidence`, symlink-safe fixes and `T1741` `LOCK_FILE_RACE` detection. Keep `core.excludesfile` local to each fixture at `/dev/null`. `cli.blood` holds one flag table per command; it drives `--help` and the argument check, so add a new flag there first. `advice.blood` holds severity, skip reasons and fixes. `coverage_scope.blood` holds Git-root resolution, shebang sniffing, shell scanning and V01 `ScopeCoverage`. `lock_race.blood` holds nested receiver parsing, `FindingEvidence` and `T1741` `LOCK_FILE_RACE`. `web_async.blood` holds the web stale-async-response analyzer. Version `1.7.0`.
