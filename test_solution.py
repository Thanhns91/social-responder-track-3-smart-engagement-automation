import tempfile
import unittest
from pathlib import Path
from solution import Engine

class WorkflowTest(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.now=10000
        self.path=Path(self.temp.name)/"state.db"
        self.engine=Engine(self.path,lambda:self.now)
        self.event=dict(message_id="demo",topic="pricing",priority="low",created_at="2026-10-10 12:00:00",platform="facebook",content="Gói CINE bao nhiêu?",ai_response="79.000đ/tháng.",response_confidence=.97,source_id="KB0003")

    def test_retry_restart_and_duplicate(self):
        for n,http in ((1,429),(2,200)):
            self.engine.fixtures["demo",n]={"simulated_publish_http":str(http),"retry_after_seconds":"30"}
        self.assertEqual(self.engine.process(self.event)["status"],"RETRY_WAIT")
        self.assertEqual(self.engine.process(self.event)["attempt"],1)
        restarted=Engine(self.path,lambda:self.now)
        restarted.fixtures=self.engine.fixtures
        self.now+=30
        self.assertEqual(restarted.tick(),1)
        self.assertEqual(restarted.process(self.event)["attempt"],2)
        self.assertEqual(sum(r["kind"]=="PUBLISHED" for r in restarted.audit("demo")),1)

    def test_review(self):
        for id,op,expect in (("yes","APPROVE","PUBLISHED"),("no","REJECT","REJECTED")):
            e=dict(self.event,message_id=id,topic="refund")
            self.engine.fixtures[id,1]={"simulated_publish_http":"200","retry_after_seconds":""}
            self.assertEqual(self.engine.process(e)["status"],"PENDING")
            r=self.engine.review(dict(message_id=id,decision=op,reviewer="GK"))
            self.assertEqual((r["status"],r["reviewer"]),(expect,"GK"))

    def test_sensitive_outranks_confidence(self):
        self.assertEqual(self.engine.process(dict(self.event,topic="security"))["action"],"ESCALATE")

