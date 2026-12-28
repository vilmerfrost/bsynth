# CLAUDE.md — `bsynth`

1. **Rule #1 (`blood guide` first):** Run `blood guide`, `blood guide std`, `blood guide packages`, `blood guide ffi`, and `blood guide list` BEFORE writing Blood code. Never guess Rust or Zig syntax.
2. **Read repo conventions:** Follow [AGENTS.md](AGENTS.md) and `../bloodtools/skills/blood-engineering/SKILL.md`.
3. **Dogfood local `bloodtools` on `PATH`:** Actively use `bbrain`, `bcomp run -- ...` (compresses by default even in non-TTY shells; `--raw`/`--verbatim` for raw), `bsynth scan --repo . --json`, `bdiff-live`, and `bloodtools doctor` during development.
4. **Blood `0.0.25` laws:** Keep new or edited functions `<= 450` lines with minimal `needs` (convention; only `btest`'s torture suite checks it mechanically, at `<= 500` lines for `fn`/`pub fn` in its own top-level files); keep `provide { std.sys.Host }` in `main.blood` and tests only.
5. **Shipping gate:** Pass `blood check && blood lint && blood test` (`0` lint findings) and `./bsynth torture-check --all --json` (`12/12`). Zero PII/private paths; never touch `logo/` or `LICENSE`.

### PR triage and audited exceptions

`pr-check` scans each touched file in full by default. Use `--changed-lines-only` for added or replaced lines only. With `--include-dirty`, this uses working tree line numbers and includes untracked files. `scan` and `pr-check` accept `# bsynth-ok: guarded by caller flock` or `// bsynth-ok: guarded by caller flock` on a finding or the preceding line. Use the source language’s comment syntax. A trimmed reason needs eight characters. CRITICAL findings always remain. Review `suppressed_count` and `suppressed` in JSON, including when display limits apply.
