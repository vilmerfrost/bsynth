# CLAUDE.md — `bsynth`

1. **Rule #1 (`blood guide` first):** Run `blood guide`, `blood guide std`, `blood guide packages`, `blood guide ffi`, and `blood guide list` BEFORE writing Blood code. Never guess Rust or Zig syntax.
2. **Read repo conventions:** Follow [AGENTS.md](AGENTS.md) and `../bloodtools/skills/blood-engineering/SKILL.md`.
3. **Dogfood local `bloodtools` on `PATH`:** Actively use `bbrain`, `bcomp run -- ...` (compresses by default even in non-TTY shells; `--raw`/`--verbatim` for raw), `bsynth scan --repo . --json`, `bdiff-live`, and `bloodtools doctor` during development.
4. **Blood `0.0.26` laws:** Keep new or edited functions `<= 450` lines with minimal `needs` (convention; only `btest`'s torture suite checks it mechanically, at `<= 500` lines for `fn`/`pub fn` in its own top-level files); keep `provide { std.sys.Host }` in `main.blood` and tests only.
5. **Shipping gate:** Pass `blood check && blood lint && blood test` (`0` lint findings) and `./bsynth torture-check --all --json` (`15/15`). Zero PII/private paths; never touch `logo/` or `LICENSE`.

### PR triage and audited exceptions

`pr-check` scans each touched file in full by default. When `--base` is omitted, it auto-detects the base ref (upstream tracking ref if ahead/different from `HEAD`, then `origin/HEAD` / `origin/main` / `main` / `origin/master` / `master`, or `HEAD` on the default branch with dirty changes; explicit `--base` stays authoritative; JSON reports `base` and `base_ref`). Use `--changed-lines-only` for added or replaced lines only. `--repo` may name a subdirectory: only changed files below it are checked, with paths from the top of the repository. With `--include-dirty`, this uses working tree line numbers and includes untracked files. `scan` and `pr-check` accept `# bsynth-ok: guarded by caller flock` or `// bsynth-ok: guarded by caller flock` behind the finding itself or alone on the line above it. A comment behind code never covers the next line, and every hazard line in a function is its own finding. Use the source language’s comment syntax. A trimmed reason needs eight characters. CRITICAL findings always remain. Review `suppressed_count` and `suppressed` in JSON, including when display limits apply.

### Severity and exit codes

Each finding has `suggested_fix`: one line of code in the language of the file. CRITICAL is a lease or lock with two owners. HIGH is a state, lock or deploy hazard. MEDIUM is a timing, report or cache file that the next run replaces. LOW is a test or fixture that writes its own files. A lock, queue or shared file stays HIGH in a test too. `pr-check` fails from `--fail-on` upward (`high` by default; `critical`, `medium`, `low` and `none` are the others). `scan` exits `1` on any finding. Exit `2` is a wrong call: an unknown or repeated flag, or a path, branch or model that does not exist. The message names it.

Torture #14 checks these answers: skip reasons, the `(+dirty)` label, severities, fixes and named errors. Torture #15 checks `STALE_ASYNC_RESPONSE` across `.vue`/`.ts`/`.tsx`/`.js`/`.jsx` (zero FPs on guarded patterns) and smart default `--base` auto-detection. `cli.blood` holds one flag table per command; it drives `--help` and the argument check, so add a new flag there first. `advice.blood` holds severity, skip reasons and fixes. `web_async.blood` holds the web stale-async-response analyzer. Version `1.5.1`.
