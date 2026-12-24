"""Offline history summary compatible with the thread/read migration guide."""

from __future__ import annotations

import hashlib
import json
import sys
from typing import Any


class HistoryError(ValueError):
    """Input is not a complete, usable thread history."""


def _digest(value: Any) -> str:
    data = json.dumps(
        value, sort_keys=True, ensure_ascii=False, separators=(",", ":")
    ).encode("utf-8")
    return hashlib.sha256(data).hexdigest()


def history_signature(thread: dict[str, Any]) -> dict[str, int | str]:
    """Return the documented turn and user/assistant message counts and hashes."""
    if not isinstance(thread, dict) or not isinstance(thread.get("turns"), list):
        raise HistoryError("invalid thread structure")
    turns = thread["turns"]
    if not turns:
        raise HistoryError("history has no turns")

    rows = []
    seen_turn_ids: set[str] = set()
    for turn in turns:
        if not isinstance(turn, dict) or not isinstance(turn.get("items"), list):
            raise HistoryError("invalid turn structure")
        turn_id = turn.get("id")
        status = turn.get("status")
        if not isinstance(turn_id, str) or not turn_id or not isinstance(status, str) or not status:
            raise HistoryError("invalid turn metadata")
        if turn_id in seen_turn_ids:
            raise HistoryError("duplicate turn")
        seen_turn_ids.add(turn_id)
        for item in turn["items"]:
            if not isinstance(item, dict) or not isinstance(item.get("type"), str):
                raise HistoryError("invalid item")
            if item["type"] in ("userMessage", "agentMessage"):
                if item.get("text") is None and item.get("content") is None:
                    raise HistoryError("missing message payload")
        messages = [
            [item.get("id"), item["type"], item.get("text"), item.get("content")]
            for item in turn["items"]
            if item["type"] in ("userMessage", "agentMessage")
        ]
        rows.append([turn_id, status, messages])

    message_count = sum(len(row[2]) for row in rows)
    if not message_count:
        raise HistoryError("history has no user or assistant messages")
    return {
        "turns": len(rows),
        "messages": message_count,
        "turns_sha256": _digest([row[:2] for row in rows]),
        "messages_sha256": _digest(rows),
    }


def _extract_thread(value: Any) -> dict[str, Any]:
    if not isinstance(value, dict) or "error" in value:
        raise HistoryError("invalid input")
    if "turns" in value:
        return value
    if isinstance(value.get("thread"), dict):
        return value["thread"]
    result = value.get("result")
    if isinstance(result, dict) and isinstance(result.get("thread"), dict):
        return result["thread"]
    raise HistoryError("thread object not found")


def main() -> int:
    try:
        value = json.load(sys.stdin)
        summary = history_signature(_extract_thread(value))
    except (ValueError, TypeError, KeyError, RecursionError):
        print("error: invalid or incomplete thread input", file=sys.stderr)
        return 2
    print(json.dumps(summary, sort_keys=True, separators=(",", ":")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
