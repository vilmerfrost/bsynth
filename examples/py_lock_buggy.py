#!/usr/bin/env python3
"""Realistic buggy Python file-lock + JSON-state service for bsynth Slice 1 demo.

Deliberate production-class bugs:
1. Non-atomic `Path.write_text` overwrites live JSON files in place (vulnerable to
   torn/corrupted JSON on crash and lost commits without fsync).
2. No monotonic fencing token check on protected writes: a worker whose lease expired
   can still mutate `state.json` after another worker reclaims `lock.json`.
3. Unhandled JSON parse errors when encountering truncated files.
"""

import json
import os
import sys
import time
from pathlib import Path

STATE_DIR = Path(os.environ.get("BSYNTH_STATE_DIR", "."))
WORKER = os.environ.get("BSYNTH_WORKER", "w0")
RECORD_ID = os.environ.get("BSYNTH_RECORD_ID", "rec-0")
STEP = int(os.environ.get("BSYNTH_STEP", "0"))
LEASE_TTL_MS = 100


def now_ms() -> int:
    return int(round(time.time() * 1000))


def read_json(path: Path, default: dict) -> dict:
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> int:
    op = sys.argv[1] if len(sys.argv) > 1 else "acquire"
    lock_path = STATE_DIR / "lock.json"
    state_path = STATE_DIR / "state.json"
    worker_path = STATE_DIR / f"worker_{WORKER}.json"
    now = now_ms()

    if op == "acquire":
        lock = read_json(lock_path, {"owner": None, "expires_ms": 0, "fence": 0})
        if lock["owner"] is None or lock["owner"] == WORKER or now >= lock["expires_ms"]:
            new_lock = {"owner": WORKER, "expires_ms": now + LEASE_TTL_MS, "fence": 0}
            lock_path.write_text(json.dumps(new_lock), encoding="utf-8")
            worker_path.write_text(json.dumps({"holds": True, "fence": 0}), encoding="utf-8")
            print(f"ACQUIRED:{WORKER}")
            return 0
        print(f"REFUSED: lock held by {lock['owner']}", file=sys.stderr)
        return 10

    if op == "renew":
        w = read_json(worker_path, {"holds": False, "fence": 0})
        if not w.get("holds"):
            print("REFUSED: worker does not hold lock", file=sys.stderr)
            return 10
        lock_path.write_text(
            json.dumps({"owner": WORKER, "expires_ms": now + LEASE_TTL_MS, "fence": 0}),
            encoding="utf-8",
        )
        print(f"RENEWED:{WORKER}")
        return 0

    if op == "write":
        w = read_json(worker_path, {"holds": False, "fence": 0})
        if not w.get("holds"):
            print("REFUSED: worker does not hold lock", file=sys.stderr)
            return 10
        state = read_json(state_path, {"records": [], "last_writer": "", "last_write_step": 0})
        if RECORD_ID not in state["records"]:
            state["records"].append(RECORD_ID)
        state["last_writer"] = WORKER
        state["last_write_step"] = STEP
        state_path.write_text(json.dumps(state), encoding="utf-8")
        print(f"COMMITTED:{RECORD_ID}")
        return 0

    if op == "release":
        w = read_json(worker_path, {"holds": False, "fence": 0})
        if not w.get("holds"):
            print("REFUSED: worker does not hold lock", file=sys.stderr)
            return 10
        worker_path.write_text(json.dumps({"holds": False, "fence": 0}), encoding="utf-8")
        if lock_path.exists():
            os.unlink(lock_path)
        print(f"RELEASED:{WORKER}")
        return 0

    print(f"REFUSED: unknown op {op}", file=sys.stderr)
    return 10


if __name__ == "__main__":
    raise SystemExit(main())
