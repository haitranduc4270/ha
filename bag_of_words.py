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


def strip_tags(text: str) -> str:
    """Gỡ thẻ HTML/XML, thay bằng khoảng trắng."""
    return re.sub(r"<[^>]+>", " ", text or "")


def tokenize(text: str) -> list[str]:
    """Tách thành từ: chỉ chuỗi chữ cái, lowercase."""
    text = (text or "").lower()
    return re.findall(r"[a-z]+", text)


def build_bow(
    text: str,
    min_len: int = MIN_WORD_LEN,
    stopwords: frozenset | None = STOPWORDS if USE_STOPWORDS else None,
    markup_words: frozenset | None = MARKUP_WORDS if FILTER_MARKUP else None,
) -> dict[str, int]:
    """Xây bag-of-words: {word: count}. Lọc từ ngắn, stopwords và từ markup."""
    text = strip_tags(text)
    words = tokenize(text)
    if stopwords:
        words = [w for w in words if w not in stopwords]
    if markup_words:
        words = [w for w in words if w not in markup_words]
    words = [w for w in words if len(w) >= min_len]
    return dict(Counter(words))


def main():
    if sys.platform == "win32":
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass

    if not os.path.isdir(DATASET_DIR):
        print(f"Không tìm thấy thư mục: {DATASET_DIR}")
        return

    txt_files = [f for f in os.listdir(DATASET_DIR) if f.endswith(".txt")]
    if not txt_files:
        print(f"Không có file .txt nào trong {DATASET_DIR}")
        return

    os.makedirs(BOW_OUTPUT_DIR, exist_ok=True)
    print(f"Đang xử lý {len(txt_files)} file từ {DATASET_DIR} → {BOW_OUTPUT_DIR}...")
    for name in sorted(txt_files):
        path = os.path.join(DATASET_DIR, name)
        out_name = os.path.splitext(name)[0] + ".bow.json"
        out_path = os.path.join(BOW_OUTPUT_DIR, out_name)
        try:
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                text = f.read()
            bow = build_bow(text)
            # Sắp xếp theo count giảm dần (dễ đọc)
            sorted_bow = dict(sorted(bow.items(), key=lambda x: (-x[1], x[0])))
            with open(out_path, "w", encoding="utf-8") as f:
                json.dump(sorted_bow, f, ensure_ascii=False, indent=0)
            print(f"  ✓ {name} → {out_name} ({len(bow)} từ)")
        except Exception as e:
            print(f"  ✗ {name}: {e}")

    print("Xong.")


if __name__ == "__main__":
    main()
