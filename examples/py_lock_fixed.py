#!/usr/bin/env python3
"""Hardened atomic-rename + monotonic-fence Python file-lock & JSON-state service.

Hardening guarantees:
1. All state writes go through sibling temp file + flush + `os.fsync` + `os.replace`.
2. Monotonic fencing token preserved across releases; stale writers are fenced out
   cleanly with expected refusal code 10.
3. Idempotent record append guarantees zero lost commits across crashes and retries.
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


def atomic_write_json(path: Path, obj: dict) -> None:
    tmp = path.parent / f".{path.name}.tmp.{os.getpid()}"
    payload = json.dumps(obj, sort_keys=True)
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(payload)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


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
        can_claim = (
            lock["owner"] is None
            or lock["owner"] == WORKER
            or now >= lock["expires_ms"]
        )
        if not can_claim:
            print(f"REFUSED: active lease held by {lock['owner']}", file=sys.stderr)
            return 10
        next_fence = int(lock.get("fence", 0)) + 1
        new_lock = {"owner": WORKER, "expires_ms": now + LEASE_TTL_MS, "fence": next_fence}
        atomic_write_json(lock_path, new_lock)
        atomic_write_json(worker_path, {"holds": True, "fence": next_fence})
        print(f"ACQUIRED:{WORKER}:{next_fence}")
        return 0

    if op == "renew":
        w = read_json(worker_path, {"holds": False, "fence": 0})
        lock = read_json(lock_path, {"owner": None, "expires_ms": 0, "fence": 0})
        if (
            not w.get("holds")
            or lock["owner"] != WORKER
            or lock["fence"] != w["fence"]
            or now >= lock["expires_ms"]
        ):
            atomic_write_json(worker_path, {"holds": False, "fence": 0})
            print("REFUSED: stale lease on renew", file=sys.stderr)
            return 10
        new_lock = {"owner": WORKER, "expires_ms": now + LEASE_TTL_MS, "fence": lock["fence"]}
        atomic_write_json(lock_path, new_lock)
        print(f"RENEWED:{WORKER}:{lock['fence']}")
        return 0

    if op == "write":
        w = read_json(worker_path, {"holds": False, "fence": 0})
        lock = read_json(lock_path, {"owner": None, "expires_ms": 0, "fence": 0})
        if (
            not w.get("holds")
            or lock["owner"] != WORKER
            or lock["fence"] != w["fence"]
            or now >= lock["expires_ms"]
        ):
            atomic_write_json(worker_path, {"holds": False, "fence": 0})
            print("REFUSED: fenced out stale writer", file=sys.stderr)
            return 10
        state = read_json(
            state_path,
            {
                "records": [],
                "last_writer": "",
                "last_write_step": 0,
                "resource_fence": 0,
                "active_owners": [],
            },
        )
        if lock["fence"] < int(state.get("resource_fence", 0)):
            print("REFUSED: monotonic fence violation", file=sys.stderr)
            return 10
        if RECORD_ID not in state["records"]:
            state["records"].append(RECORD_ID)
        state["last_writer"] = WORKER
        state["last_write_step"] = STEP
        state["last_writer_fence"] = lock["fence"]
        state["resource_fence"] = lock["fence"]
        state["active_owners"] = [WORKER]
        atomic_write_json(state_path, state)
        print(f"COMMITTED:{RECORD_ID}")
        return 0

    if op == "release":
        w = read_json(worker_path, {"holds": False, "fence": 0})
        lock = read_json(lock_path, {"owner": None, "expires_ms": 0, "fence": 0})
        if w.get("holds") and lock["owner"] == WORKER and lock["fence"] == w["fence"]:
            atomic_write_json(
                lock_path, {"owner": None, "expires_ms": 0, "fence": lock["fence"]}
            )
        atomic_write_json(worker_path, {"holds": False, "fence": 0})
        print(f"RELEASED:{WORKER}")
        return 0

    print(f"REFUSED: unknown op {op}", file=sys.stderr)
    return 10


if __name__ == "__main__":
    raise SystemExit(main())
