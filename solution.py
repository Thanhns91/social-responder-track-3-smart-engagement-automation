"""Quyết định theo policy, hàng đợi duyệt, nhật ký và mô phỏng gửi."""
import json
import re
import sqlite3
import time
from contextlib import contextmanager
from datetime import datetime, timezone, timedelta
from runner import main, table, ROOT


class Engine:
    input_table = "Social_Events"

    def __init__(self, db=None, clock=time.time):
        self.db = str(db or ROOT/"workflow.sqlite3")
        self.clock = clock
        self.kb = {r["source_id"]:r for r in table("Knowledge")}
        settings = {r["rule_id"]:r["setting_value"] for r in table("Automation_Policy")}
        self.threshold = float(settings["AUTO001"])
        self.retries = int(settings["AUTO006"])
        self.limit = int(settings["AUTO009"])
        self.fixtures = {(r["message_id"],int(float(r["delivery_attempt"]))):r for r in table("Delivery_Simulator")}
        with self.transaction() as con:
            con.executescript("""
                CREATE TABLE IF NOT EXISTS jobs (
                  id TEXT PRIMARY KEY, payload TEXT, action TEXT, reason TEXT,
                  status TEXT, attempt INTEGER DEFAULT 0, due REAL DEFAULT 0, reviewer TEXT);
                CREATE TABLE IF NOT EXISTS log (
                  seq INTEGER PRIMARY KEY, id TEXT, timestamp REAL, kind TEXT, detail TEXT);
                CREATE INDEX IF NOT EXISTS log_id ON log(id);
                CREATE TABLE IF NOT EXISTS published (id TEXT PRIMARY KEY, platform TEXT, timestamp REAL);
            """)

    @contextmanager
    def transaction(self):
        con = sqlite3.connect(self.db,timeout=15)
        con.row_factory = sqlite3.Row
        try:
            con.execute("BEGIN IMMEDIATE")
            yield con
            con.commit()
        except Exception:
            con.rollback()
            raise
        finally:
            con.close()

    def decision(self,e):
        topic=e["topic"]
        message=e["content"]+" "+(e.get("ai_response") or "")
        if topic in ("legal","security") or re.search(r"\b(?:\d[ -]?){10,16}\b", message):
            return "ESCALATE","AUTO003 · pháp lý, bảo mật hoặc thông tin riêng tư"
        if topic in ("spam","other") or str(e.get("spam")).lower()=="true":
            return "IGNORE","AUTO004 · spam hoặc không liên quan"
        if topic in ("payment","refund","complaint"):
            return "HUMAN_REVIEW","AUTO002 · cần người hỗ trợ"
        r=self.kb.get(e.get("source_id"))
        t=e["created_at"]
        live=r and r["valid_from"]<=t and (not r["valid_to"] or t<r["valid_to"]) and (not r["film_id"] or r["film_id"]==e.get("film_id"))
        if not live or float(e.get("response_confidence") or 0)<self.threshold:
            return "HUMAN_REVIEW","AUTO005 · thiếu căn cứ còn hiệu lực hoặc độ tin cậy thấp"
        if e["priority"]!="low" or topic not in ("pricing","subscription","general_question","feedback","promotion","release_schedule","episode_availability"):
            return "HUMAN_REVIEW","AUTO001 · cần xác minh rủi ro hoặc chủ đề"
        reply=(e.get("ai_response") or "").strip()
        if not reply or len(reply)>350:
            return "HUMAN_REVIEW","POL · kiểm tra nội dung trước khi gửi"
        return "AUTO_REPLY","AUTO001 · đủ điều kiện gửi mô phỏng"

    def log(self,c,id,kind,detail):
        c.execute("INSERT INTO log(id,timestamp,kind,detail) VALUES(?,?,?,?)",(id,self.clock(),kind,detail))

    def step(self,c,id):
        j=c.execute("SELECT * FROM jobs WHERE id=?",(id,)).fetchone()
        now=self.clock()
        if j["status"] not in ("READY","RETRY_WAIT") or now<j["due"]:
            return
        e=json.loads(j["payload"])
        window=c.execute("SELECT count(*),min(timestamp) FROM published WHERE platform=? AND timestamp>?",(e["platform"],now-60)).fetchone()
        if window[0]>=self.limit:
            c.execute("UPDATE jobs SET due=?,status='RETRY_WAIT' WHERE id=?",(window[1]+60,id))
            self.log(c,id,"THROTTLE","AUTO009")
            return
        n=j["attempt"]+1
        fixture=self.fixtures.get((id,n))
        http=int(float(fixture["simulated_publish_http"])) if fixture and fixture["simulated_publish_http"] else 0
        self.log(c,id,"ATTEMPT",json.dumps({"attempt":n,"http":http,"request_key":"reply:"+id}))
        due=0
        if 200<=http<300:
            c.execute("INSERT INTO published VALUES(?,?,?)",(id,e["platform"],now))
            status="PUBLISHED"
        elif fixture and http in (0,429,500,502,504) and n<=self.retries:
            due=now+max(2**n,int(float(fixture["retry_after_seconds"] or 0)))
            status="RETRY_WAIT"
        else:
            status="FAILED"
        c.execute("UPDATE jobs SET attempt=?,due=?,status=? WHERE id=?",(n,due,status,id))
        self.log(c,id,status,"Simulator" if fixture else "Thiếu lượt mô phỏng")

    def summary(self,c,id):
        result=dict(c.execute("SELECT id AS message_id,action,reason,status,attempt,due,reviewer FROM jobs WHERE id=?",(id,)).fetchone())
        return result

    def process(self,e):
        if e.get("pipeline_stage","RESPONSE_EVALUATED")!="RESPONSE_EVALUATED":
            raise ValueError("Cần sự kiện RESPONSE_EVALUATED")
        id=e["message_id"]
        with self.transaction() as c:
            if not c.execute("SELECT 1 FROM jobs WHERE id=?",(id,)).fetchone():
                act,why=self.decision(e)
                status={"AUTO_REPLY":"READY","ESCALATE":"ESCALATED","HUMAN_REVIEW":"PENDING","IGNORE":"IGNORED"}[act]
                c.execute("INSERT INTO jobs(id,payload,action,reason,status) VALUES(?,?,?,?,?)",(id,json.dumps(e),act,why,status))
                self.log(c,id,act,why)
            self.step(c,id)
            return self.summary(c,id)

    def review(self,p):
        id=p["message_id"]; who=p["reviewer"].strip(); op=p["decision"].upper()
        if op not in ("APPROVE","REJECT") or not who:
            raise ValueError("Cần reviewer và APPROVE/REJECT")
        with self.transaction() as c:
            j=c.execute("SELECT * FROM jobs WHERE id=?",(id,)).fetchone()
            if not j or j["status"]!="PENDING":
                raise ValueError("Ca chưa ở hàng đợi duyệt")
            if op=="APPROVE" and not (json.loads(j["payload"]).get("ai_response") or "").strip():
                raise ValueError("Không có nội dung để duyệt gửi")
            c.execute("UPDATE jobs SET reviewer=?,status=? WHERE id=?",(who,"READY" if op=="APPROVE" else "REJECTED",id))
            self.log(c,id,op,who)
            self.step(c,id)
            return self.summary(c,id)

    def tick(self):
        with self.transaction() as c:
            ids=[r[0] for r in c.execute("SELECT id FROM jobs WHERE status='RETRY_WAIT' AND due<=?",(self.clock(),))]
            for id in ids:
                self.step(c,id)
            return len(ids)

    def queue(self):
        with self.transaction() as c:
            return [dict(r) for r in c.execute("SELECT id AS message_id,reason,payload FROM jobs WHERE status='PENDING' ORDER BY rowid")]

    def audit(self,id):
        with self.transaction() as c:
            return [dict(r) for r in c.execute("SELECT timestamp,kind,detail FROM log WHERE id=? ORDER BY seq",(id,))]


def worker(engine):
    import threading
    def run():
        while True:
            time.sleep(1)
            engine.tick()
    threading.Thread(target=run,daemon=True).start()


if __name__=="__main__":
    import sys
    engine=Engine()
    if "--serve" in sys.argv:
        worker(engine)
    main(engine)

