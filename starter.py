import argparse
import csv
import json
from itertools import islice
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"


def inputs():
    with (DATA / "Social_Events.csv").open(encoding="utf-8-sig", newline="") as stream:
        yield from csv.DictReader(stream)


def process(event):
    # Thay bằng phần xử lý M1–M4 của đội trước khi nộp bài.
    raise NotImplementedError("Đội thi cần cài đặt hàm process(event).")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Đọc dữ liệu đề thi theo dòng JSON.")
    parser.add_argument("--limit", type=int, default=3)
    parser.add_argument("--run", action="store_true", help="Chạy hàm process của đội.")
    args = parser.parse_args()
    if args.limit < 0:
        parser.error("--limit phải lớn hơn hoặc bằng 0")
    for event in islice(inputs(), args.limit):
        print(json.dumps(process(event) if args.run else event, ensure_ascii=False))
