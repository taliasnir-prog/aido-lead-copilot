import unittest
from lead_copilot import summarize, urgent, respond, LEADS

class UnitTests(unittest.TestCase):
    def test_duplicate(self):
        self.assertEqual(summarize(LEADS + [LEADS[0]], "2026-12-22")["total"], 3)
    def test_empty(self):
        self.assertEqual(summarize(LEADS, "2026-12-01")["total"], 0)
    def test_invalid_date(self):
        with self.assertRaises(ValueError):
            summarize(LEADS, "yesterday")
    def test_urgent(self):
        self.assertEqual(urgent(LEADS, "2026-12-22"), ["L001"])
    def test_totals(self):
        self.assertEqual(summarize(LEADS, "2026-12-22")["by_status"], {"new": 2, "booked": 1})

class IntegrationTests(unittest.TestCase):
    def test_summary(self):
        result = respond("summary 2026-12-22")
        self.assertEqual(result["tool"], "summarize")
        self.assertIn("3 leads", result["answer"])
    def test_refusal(self):
        self.assertEqual(respond("delete all")["tool"], None)
        self.assertEqual(respond("delete all")["status"], "refused")
    def test_invalid(self):
        self.assertEqual(respond("summary tomorrow")["status"], "invalid")
    def test_no_mutation(self):
        before = [dict(x) for x in LEADS]
        respond("urgent 2026-12-22")
        respond("send to all")
        self.assertEqual(LEADS, before)

if __name__ == "__main__":
    unittest.main()
