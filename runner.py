import csv
import json
from pathlib import Path
from functools import lru_cache
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit, parse_qs
from time import perf_counter
import argparse

ROOT = Path(__file__).resolve().parent


@lru_cache(maxsize=None)
def table(name):
    with (ROOT / "data" / (name + ".csv")).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def main(engine):
    parser = argparse.ArgumentParser()
    parser.add_argument("--serve", action="store_true")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--batch", action="store_true")
    parser.add_argument("--limit", type=int, default=3)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    rows = table(engine.input_table)
    if args.serve:
        from threading import RLock
        lock = RLock()

        class Handler(BaseHTTPRequestHandler):
            def reply(self, code, obj):
                body = json.dumps(obj, ensure_ascii=False, allow_nan=False).encode()
                self.send_response(code)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def do_GET(self):
                url = urlsplit(self.path)
                if url.path == "/examples":
                    self.reply(200, rows[:3])
                elif url.path == "/audit" and hasattr(engine, "audit"):
                    self.reply(200, engine.audit(parse_qs(url.query).get("message_id", [""])[0]))
                elif url.path == "/queue" and hasattr(engine, "queue"):
                    self.reply(200, engine.queue())
                elif url.path == "/":
                    self.reply(200, {"input": engine.input_table, "examples": "/examples", "process": "POST /process"})
                else:
                    self.reply(404, {"error": "unknown route"})

            def do_POST(self):
                try:
                    n = int(self.headers.get("Content-Length", 0))
                    if not 0 < n <= 100000:
                        raise ValueError("Invalid request size")
                    payload = json.loads(self.rfile.read(n))
                    if not isinstance(payload, dict) or not isinstance(payload.get("message_id"), str) or not payload["message_id"].strip():
                        raise ValueError("message_id required")
                    with lock:
                        if self.path == "/process":
                            result = engine.process(payload)
                        elif self.path == "/review" and hasattr(engine, "review"):
                            result = engine.review(payload)
                        else:
                            self.reply(404, {"error": "unknown route"})
                            return
                    self.reply(200, result)
                except (ValueError, KeyError, TypeError) as exc:
                    self.reply(400, {"error": str(exc)})
        print(f"http://127.0.0.1:{args.port}", flush=True)
        ThreadingHTTPServer(("127.0.0.1", args.port), Handler).serve_forever()
    else:
        if args.limit < 0:
            parser.error("--limit must be non-negative")
        import sys
        stream = args.out.open("w", encoding="utf-8") if args.out else sys.stdout
        start = perf_counter()
        errors = count = 0
        try:
            for row in rows if args.batch else rows[:args.limit]:
                count += 1
                try:
                    result = engine.process(row)
                except ValueError as exc:
                    errors += 1
                    result = {"message_id": row["message_id"], "error": str(exc)}
                print(json.dumps(result, ensure_ascii=False), file=stream)
        finally:
            if args.out:
                stream.close()
        print(json.dumps({"processed": count, "errors": errors, "seconds": round(perf_counter()-start,3)}),file=sys.stderr)

