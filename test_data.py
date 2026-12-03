import unittest
from runner import table


class DatasetTest(unittest.TestCase):
    def test_input(self):
        rows = table("Social_Events")
        self.assertEqual(len(rows), 1700)
        ids = [row["message_id"] for row in rows]
        self.assertTrue(all(ids))
        self.assertEqual(len(ids), len(set(ids)))
        self.assertTrue(all(row["pipeline_stage"] == "RESPONSE_EVALUATED" for row in rows))
