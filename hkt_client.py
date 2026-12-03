"""Client HKT: HKT_URL và HKT_API_KEY do BTC cấp; cài websocket-client."""
import argparse
import json
import os
from urllib.parse import urlsplit
from solution import Engine


def receive(socket, engine):
    socket.send(json.dumps({"type":"start","speed":2.0}))
    while True:
        raw=socket.recv()
        if not raw:
            return
        frame=json.loads(raw)
        kind=frame.get("type")
        if kind=="event":
            ids={key:frame[key] for key in ("event_id","run_id")}
            socket.send(json.dumps(dict(type="ack",**ids,sequence_number=frame["sequence_number"],confirm=True)))
            result=engine.process(frame["payload"])
            socket.send(json.dumps(dict(type="submit_result",**ids,output=result),ensure_ascii=False))
        elif kind in ("stream_completed","run_completed"):
            return
        elif kind=="error":
            raise RuntimeError(str(frame.get("message","HKT error")))
        elif kind=="submission_received":
            print(frame.get("event_id",""), frame.get("status",""))


if __name__=="__main__":
    import websocket
    url=os.environ["HKT_URL"]
    target=urlsplit(url)
    if target.scheme!="wss" and not (target.scheme=="ws" and target.hostname in ("localhost","127.0.0.1")):
        raise ValueError("Dùng wss:// cho máy chủ từ xa.")
    engine=Engine()
    from solution import worker
    worker(engine)
    socket=websocket.create_connection(url,header=["X-API-Key: "+os.environ["HKT_API_KEY"]])
    try:
        hello=json.loads(socket.recv())
        if hello.get("type")!="connection_established":
            raise RuntimeError("Chưa xác nhận kết nối.")
        receive(socket,engine)
    finally:
        socket.close()

