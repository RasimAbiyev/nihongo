"""Tiny Leitner spaced-repetition store."""
import json
import os
import random
from datetime import date, timedelta
from pathlib import Path

INTERVALS = [0, 1, 2, 4, 8, 16]  # days per box


def home():
    return Path(os.environ.get("NIHONGO_HOME", Path.home() / ".nihongo"))


def load():
    p = home() / "progress.json"
    if p.exists():
        return json.loads(p.read_text(encoding="utf-8"))
    return {}


def save(state):
    h = home()
    h.mkdir(parents=True, exist_ok=True)
    (h / "progress.json").write_text(
        json.dumps(state, ensure_ascii=False, indent=1), encoding="utf-8"
    )


def pick(keys, state, n, today=None):
    today = (today or date.today()).isoformat()
    due = sorted((k for k in keys if k in state and state[k]["due"] <= today),
                 key=lambda k: state[k]["due"])
    new = [k for k in keys if k not in state]
    session = due[:n]
    session += new[: max(0, n - len(session))]
    random.shuffle(session)
    return session


def grade(state, key, ok, today=None):
    today = today or date.today()
    box = state.get(key, {"box": 0})["box"]
    box = min(box + 1, 5) if ok else 0
    state[key] = {"box": box, "due": (today + timedelta(days=INTERVALS[box])).isoformat()}


def stats(state, prefix, total, today=None):
    today = (today or date.today()).isoformat()
    mine = {k: v for k, v in state.items() if k.startswith(prefix + ":")}
    return {
        "total": total,
        "seen": len(mine),
        "due": sum(1 for v in mine.values() if v["due"] <= today),
        "mastered": sum(1 for v in mine.values() if v["box"] >= 4),
    }
