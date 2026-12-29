"""Tests the workflow with fake AI answers, so Ollama isn't needed."""

import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).parent.parent))

import agents
import database
import guides
import llm

SOFTWARE = {"category": "software", "urgency": "high"}
FIX = {"guide": "blue_screen", "reply": "1. Write down the stop code."}


class TestAssistant(unittest.TestCase):
    def test_search_finds_the_right_guide(self):
        self.assertEqual(next(iter(guides.search("wifi keeps dropping"))), "wifi")

    def test_good_reply_passes(self):
        answers = [SOFTWARE, FIX, {"approved": True, "reason": "Matches."}]
        with patch("llm.ask", side_effect=answers):
            result = agents.run("blue screen after a driver update")
        self.assertFalse(result["escalate"])
        self.assertEqual(result["guide"], "blue_screen")

    def test_bad_reply_is_escalated(self):
        answers = [SOFTWARE, FIX, {"approved": False, "reason": "Extra step."}]
        with patch("llm.ask", side_effect=answers):
            self.assertTrue(agents.run("blue screen")["escalate"])

    def test_unfinished_check_is_escalated(self):
        answers = [SOFTWARE, FIX, llm.ModelError("cut off")]
        with patch("llm.ask", side_effect=answers):
            self.assertTrue(agents.run("blue screen")["escalate"])

    def test_security_always_goes_to_a_person(self):
        with patch("llm.ask", return_value={"category": "security", "urgency": "high"}) as ask:
            self.assertTrue(agents.run("I clicked a bad link")["escalate"])
        self.assertEqual(ask.call_count, 1)

    def test_no_matching_guide_is_escalated(self):
        with patch("llm.ask", return_value=SOFTWARE):
            self.assertTrue(agents.run("zzz qqq")["escalate"])

    def test_ticket_is_saved(self):
        with tempfile.TemporaryDirectory() as folder:
            file = os.path.join(folder, "test.db")
            database.save({"ticket": "t", "guide": "none", "reply": "", "reason": "",
                           **SOFTWARE}, "escalated", file)
            self.assertEqual(database.history(file)[0][3], "escalated")


if __name__ == "__main__":
    unittest.main()
