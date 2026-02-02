"""
Tạo bag-of-words (word -> count) cho từng báo cáo TXT trong thư mục dataset.
Mỗi file .txt sẽ có file tương ứng .bow.json (cùng tên, đuôi .bow.json).
- Bỏ nội dung HTML/XML tags, chỉ lấy chữ.
- Token: chuỗi chữ cái (a-z, A-Z), chuyển lowercase.
- Tùy chọn: bỏ stopwords, lọc từ quá ngắn.
"""

import json
import os
import re
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, as_completed

# Thư mục báo cáo (input); thư mục ghi file .bow.json (output)
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DATASET_DIR = os.path.join(SCRIPT_DIR, "dataset")
BOW_OUTPUT_DIR = os.path.join(SCRIPT_DIR, "bow")

# Chỉ lấy từ có độ dài >= MIN_WORD_LEN
MIN_WORD_LEN = 2
# Bỏ stopwords tiếng Anh phổ biến (giảm nhiễu)
USE_STOPWORDS = True

# Stopwords đơn giản (không cần thư viện ngoài)
STOPWORDS = frozenset(
    "a an the and or but in on at to for of with by from as is was are were been be have has had do does did will would could should may might must can shall i we you he she it they this that these those am is are".split()
)
# Từ thường gặp trong markup HTML/CSS/XBRL (bỏ để BoW tập trung nội dung báo cáo)
MARKUP_WORDS = frozenset(
    "font style px span padding pt size div td bottom align family left vertical top text us next din pro serif sans http right fasb light gaap role org color background efd xmlns xlink href id class width height margin border display none".split()
)
FILTER_MARKUP = True
# Số process xử lý song song (None = số CPU)
N_JOBS = None

# Regex pre-compile (tránh compile mỗi lần)
_TAG_RE = re.compile(r"<[^>]+>")
_WORD_RE = re.compile(r"[a-z]+")


def _word_iter(segments, min_len, stopwords, markup_words):
    """Generator: yield từ hợp lệ từ các segment (giữa thẻ), không tạo list khổng lồ."""
    for seg in segments:
        seg_lower = seg.lower()
        for m in _WORD_RE.finditer(seg_lower):
            w = m.group()
            if len(w) < min_len:
                continue
            if stopwords and w in stopwords:
                continue
            if markup_words and w in markup_words:
                continue
            yield w


def build_bow(
    text: str,
    min_len: int = MIN_WORD_LEN,
    stopwords: frozenset | None = STOPWORDS if USE_STOPWORDS else None,
    markup_words: frozenset | None = MARKUP_WORDS if FILTER_MARKUP else None,
) -> dict[str, int]:
    """Xây bag-of-words: {word: count}. Một lần quét, generator → Counter (ít bộ nhớ, nhanh hơn)."""
    segments = _TAG_RE.split(text or "")
    gen = _word_iter(segments, min_len, stopwords, markup_words)
    return dict(Counter(gen))


def _process_one(args):
    """Xử lý một file (dùng trong process pool)."""
    path, out_path, name = args
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            text = f.read()
        bow = build_bow(text)
        sorted_bow = dict(sorted(bow.items(), key=lambda x: (-x[1], x[0])))
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(sorted_bow, f, ensure_ascii=False, indent=0)
        return (name, len(bow), None)
    except Exception as e:
        return (name, 0, str(e))


def main():
    if sys.platform == "win32":
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass

    if not os.path.isdir(DATASET_DIR):
        print(f"Không tìm thấy thư mục: {DATASET_DIR}")
        return

    txt_files = sorted(f for f in os.listdir(DATASET_DIR) if f.endswith(".txt"))
    if not txt_files:
        print(f"Không có file .txt nào trong {DATASET_DIR}")
        return

    os.makedirs(BOW_OUTPUT_DIR, exist_ok=True)
    n_jobs = N_JOBS if N_JOBS is not None else max(1, (os.cpu_count() or 4) - 1)
    tasks = [
        (
            os.path.join(DATASET_DIR, name),
            os.path.join(BOW_OUTPUT_DIR, os.path.splitext(name)[0] + ".bow.json"),
            name,
        )
        for name in txt_files
    ]
    print(f"Đang xử lý {len(txt_files)} file từ {DATASET_DIR} → {BOW_OUTPUT_DIR} (n_jobs={n_jobs})...")
    done = 0
    with ProcessPoolExecutor(max_workers=n_jobs) as executor:
        for future in as_completed(executor.submit(_process_one, t) for t in tasks):
            name, n_words, err = future.result()
            done += 1
            if err:
                print(f"  ✗ {name}: {err}")
            else:
                out_name = os.path.splitext(name)[0] + ".bow.json"
                print(f"  ✓ {name} → {out_name} ({n_words} từ) [{done}/{len(txt_files)}]")
    print("Xong.")


if __name__ == "__main__":
    main()
