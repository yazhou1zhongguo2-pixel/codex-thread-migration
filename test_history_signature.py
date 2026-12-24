import contextlib
import io
import json
import unittest
from copy import deepcopy
from unittest.mock import patch

import demo
import history_signature as hs


def sample():
    return {"turns": [{"id": "t1", "status": "completed", "items": [
        {"id": "m1", "type": "userMessage", "text": "你好 🌱"},
        {"id": "tool1", "type": "toolOutput", "text": "ignored"},
        {"id": "m2", "type": "agentMessage", "text": "答复"},
    ]}]}


class HistorySignatureTests(unittest.TestCase):
    def test_exact_fields_and_unicode(self):
        result = hs.history_signature(sample())
        self.assertEqual(set(result), {"turns", "messages", "turns_sha256", "messages_sha256"})
        self.assertEqual((result["turns"], result["messages"]), (1, 2))

    def test_tool_output_is_ignored(self):
        original = hs.history_signature(sample())
        changed = sample()
        changed["turns"][0]["items"][1]["text"] = "different private output"
        self.assertEqual(original, hs.history_signature(changed))

    def test_content_change_affects_only_message_digest(self):
        thread = sample()
        item = thread["turns"][0]["items"][0]
        item["content"] = [{"type": "text", "text": item.pop("text")}]
        first = hs.history_signature(thread)
        item["content"][0]["text"] += "!"
        second = hs.history_signature(thread)
        self.assertEqual(first["turns_sha256"], second["turns_sha256"])
        self.assertNotEqual(first["messages_sha256"], second["messages_sha256"])

    def test_input_shapes(self):
        for value in (sample(), {"thread": sample()}, {"result": {"thread": sample()}}):
            self.assertEqual(hs._extract_thread(value), sample())
        for bad in (None, {}, {"type": "userMessage", "id": "m3"}):
            thread = sample()
            thread["turns"][0]["items"].append(bad)
            with self.assertRaises(hs.HistoryError):
                hs.history_signature(thread)

    def test_message_and_turn_order_change_hashes(self):
        base = sample()
        reversed_items = sample()
        reversed_items["turns"][0]["items"][0], reversed_items["turns"][0]["items"][2] = reversed_items["turns"][0]["items"][2], reversed_items["turns"][0]["items"][0]
        self.assertNotEqual(hs.history_signature(base)["messages_sha256"], hs.history_signature(reversed_items)["messages_sha256"])
        two = {"turns": [base["turns"][0], {"id": "t2", "status": "completed", "items": [{"type": "userMessage", "text": "x"}]}]}
        flipped = {"turns": list(reversed(two["turns"]))}
        self.assertNotEqual(hs.history_signature(two)["turns_sha256"], hs.history_signature(flipped)["turns_sha256"])

    def test_rejects_empty_duplicate_or_missing_items(self):
        for value in (
            {"turns": []},
            {"turns": [{"id": "same", "status": "completed", "items": []}, {"id": "same", "status": "completed", "items": []}]},
            {"turns": [{"id": "t", "status": "completed"}]},
            {"turns": [{"id": "t", "status": "completed", "items": [{"type": "toolOutput"}]}]},
        ):
            with self.subTest(value=value), self.assertRaises(hs.HistoryError):
                hs.history_signature(value)

    def test_cli_accepts_thread_read_wrapper_and_prints_counts_only(self):
        out = io.StringIO()
        with patch("sys.stdin", io.StringIO(json.dumps({"result": {"thread": sample()}}))), contextlib.redirect_stdout(out):
            self.assertEqual(hs.main(), 0)
        parsed = json.loads(out.getvalue())
        self.assertEqual(parsed["messages"], 2)
        self.assertNotIn("你好", out.getvalue())

    def test_cli_error_does_not_leak_input(self):
        secret = "private-marker-42"
        out, err = io.StringIO(), io.StringIO()
        with patch("sys.stdin", io.StringIO(secret)), contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            self.assertEqual(hs.main(), 2)
        self.assertEqual(out.getvalue(), "")
        self.assertNotIn(secret, err.getvalue())


class HandoffDemoTests(unittest.TestCase):
    def setUp(self):
        self.before = demo.sample()
        self.after = deepcopy(self.before)
        self.after["turns"].append({"id": "check", "status": "completed", "items": []})

    def test_known_followup(self):
        self.assertEqual(demo.compare(self.before, self.after, "check"),
                         "original history matches")

    def test_rejects_wrong_thread(self):
        self.after["id"] = "other"
        self.assertEqual(demo.compare(self.before, self.after, "check"), "different thread")

    def test_rejects_edit_or_status_change(self):
        for field in ("items", "status"):
            with self.subTest(field=field):
                changed = deepcopy(self.after)
                changed["turns"][0][field] = [] if field == "items" else "interrupted"
                self.assertEqual(demo.compare(self.before, changed, "check"),
                                 "original history changed")

    def test_rejects_unexpected_suffix_or_reordering(self):
        a, b, c = self.after["turns"]
        for turns in ([a, b], [a, c], [b, a, c], [a, b, c, c],
                      [a, b, dict(c, id="other")], [a, b, dict(c, status="inProgress")]):
            with self.subTest(ids=[t["id"] for t in turns]):
                self.assertEqual(demo.compare(self.before, dict(self.after, turns=turns), "check"),
                                 "unexpected turn sequence")


if __name__ == "__main__":
    unittest.main()
