"""
Chuyển các file .bow.json trong thư mục bow sang CSV (word, count) để dễ đọc.
Mỗi file xxx.bow.json → xxx.bow.csv (cùng thư mục).
"""

import csv
import json
import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BOW_DIR = os.path.join(SCRIPT_DIR, "bow")
BOW_CSV_DIR = os.path.join(SCRIPT_DIR, "bow_csv")

def main():
    if sys.platform == "win32":
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass

    if not os.path.isdir(BOW_DIR):
        print(f"Không tìm thấy thư mục: {BOW_DIR}")
        return

    json_files = sorted(f for f in os.listdir(BOW_DIR) if f.endswith(".json"))
    if not json_files:
        print(f"Không có file .json nào trong {BOW_DIR}")
        return

    print(f"Đang chuyển {len(json_files)} file từ {BOW_DIR} sang CSV...")
    for name in json_files:
        path = os.path.join(BOW_DIR, name)
        out_name = name.replace(".json", ".csv")
        out_path = os.path.join(BOW_CSV_DIR, out_name)
        try:
            with open(path, "r", encoding="utf-8") as f:
                bow = json.load(f)
            with open(out_path, "w", encoding="utf-8", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(["word", "count"])
                for word, count in bow.items():
                    writer.writerow([word, count])
            print(f"  ✓ {name} → {out_name} ({len(bow)} dòng)")
        except Exception as e:
            print(f"  ✗ {name}: {e}")
    print("Xong.")


if __name__ == "__main__":
    main()
