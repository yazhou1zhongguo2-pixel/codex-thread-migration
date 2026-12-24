"""Offline illustration using synthetic, oldest-first turns. No Codex access."""

from copy import deepcopy

from history_signature import history_signature


def sample():
    return {
        "id": "demo-thread",
        "turns": [
            {"id": "start", "status": "completed", "items": [
                {"id": "a", "type": "userMessage", "text": "Use blue."},
            ]},
            {"id": "pause", "status": "completed", "items": [
                {"id": "b", "type": "agentMessage", "text": "Paused."},
            ]},
        ],
    }


def compare(before, after, expected_check_id):
    """Assume complete, validated snapshots and one known verification turn."""
    if not before.get("id") or before["id"] != after.get("id"):
        return "different thread"
    original = [turn["id"] for turn in before["turns"]]
    current = [turn["id"] for turn in after["turns"]]
    if (not expected_check_id or expected_check_id in original
            or current != original + [expected_check_id]
            or after["turns"][-1]["status"] != "completed"):
        return "unexpected turn sequence"
    prefix = {"turns": after["turns"][:-1]}
    if history_signature(before) != history_signature(prefix):
        return "original history changed"
    return "original history matches"


def main():
    before = sample()
    after = deepcopy(before)
    after["turns"].append({
        "id": "check", "status": "completed",
        "items": [{"id": "c", "type": "agentMessage", "text": "Checked."}],
    })
    edited = deepcopy(after)
    edited["turns"][0]["items"][0]["text"] = "Use green."
    unknown = deepcopy(after)
    unknown["turns"][-1]["id"] = "other-work"

    print("Offline demo | synthetic data only")
    print("2 turns + 1 known check  ->", compare(before, after, "check"))
    print("Same count, old edit     ->", compare(before, edited, "check"))
    print("Same count, unknown turn ->", compare(before, unknown, "check"))


if __name__ == "__main__":
    main()
