"""
Tải SEC EDGAR filings dạng TXT qua API chính thức (không dùng thư viện sec_edgar_downloader).
- Submissions API: https://data.sec.gov/submissions/CIK{cik}.json
- File TXT: https://www.sec.gov/Archives/edgar/data/{cik}/{accession}.txt
- Tuân thủ SEC: User-Agent bắt buộc; rate limit tối đa 10 requests/giây (dùng 8 req/s có margin).
  Ref: https://www.sec.gov/search-filings/edgar-search-assistance/accessing-edgar-data
"""

import json
import os
import re
import time

import pandas as pd

# Tắt proxy môi trường trước khi import requests (tránh lỗi proxy 127.0.0.1)
for _k in ("HTTP_PROXY", "HTTPS_PROXY", "http_proxy", "https_proxy"):
    os.environ.pop(_k, None)

import requests
import sys

# Windows: in tiếng Việt được trên console
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

# Session không dùng proxy hệ thống — dùng cho mọi request tới SEC
_session = requests.Session()
_session.trust_env = False
_session.headers.update({
    "User-Agent": "Haposoft haitd@haposoft.com",
    "Accept-Encoding": "gzip, deflate",
})
_session.proxies = {"http": None, "https": None}

# --- Cấu hình ---
OUTPUT_DIR = "D:/ha/dataset"
FORM_TYPE = "10-K"
AMOUNT = 23
# Đường dẫn file danh sách công ty CSV (cột Mã CIK (SEC) dùng làm EQUITY_IDS)
COMPANIES_CSV_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "source", "companies.csv")

# Tên cột CIK trong CSV
CSV_CIK_COLUMN = "Mã CIK (SEC)"
# Số dòng đầu đọc từ CSV: None = đọc hết, n = chỉ đọc n dòng đầu
CSV_TOP_N = 375


def _load_equity_ids_from_csv(path, cik_column=CSV_CIK_COLUMN, top_n=None):
    """Đọc danh sách CIK từ file CSV bằng pandas; trả về list CIK (10 chữ số). top_n: chỉ lấy n dòng đầu (None = hết)."""
    try:
        df = pd.read_csv(path, encoding="utf-8-sig")
        if top_n is not None:
            df = df.head(top_n)
        if cik_column not in df.columns:
            return []
        ids = []
        for raw in df[cik_column].dropna().astype(str):
            raw = (raw or "").strip()
            if not raw:
                continue
            cik = "".join(c for c in raw if c.isdigit()).zfill(10)
            if len(cik) == 10:
                ids.append(cik)
        return ids
    except FileNotFoundError:
        return []
    except Exception:
        return []


EQUITY_IDS = _load_equity_ids_from_csv(COMPANIES_CSV_PATH, top_n=CSV_TOP_N)
if not EQUITY_IDS:
    EQUITY_IDS = []  # fallback nếu không đọc được file

# SEC yêu cầu khai báo User-Agent (bắt buộc)
HEADERS = {
    "User-Agent": "Haposoft haitd@haposoft.com",
    "Accept-Encoding": "gzip, deflate",
    "Host": "www.sec.gov",
}

# --- Rate limit (SEC chính thức: tối đa 10 requests/giây) ---
# Nguồn: https://www.sec.gov/search-filings/edgar-search-assistance/accessing-edgar-data
# "Current max request rate: 10 requests/second." — vượt có thể bị giới hạn theo IP.
SEC_MAX_REQUESTS_PER_SECOND = 10
# Dùng dưới ngưỡng: 8 req/s → delay 1/8 = 0.125s giữa mỗi request (có margin an toàn)
SEC_TARGET_RPS = min(8, SEC_MAX_REQUESTS_PER_SECOND - 1)
SEC_DELAY = 1.0 / SEC_TARGET_RPS  # 0.125 giây
NO_PROXY = {"http": None, "https": None}


def _rate_limit():
    time.sleep(SEC_DELAY)


def get_ticker_to_cik():
    """Lấy mapping ticker -> CIK từ company_tickers.json (chỉ US)."""
    url = "https://www.sec.gov/files/company_tickers.json"
    try:
        r = _session.get(url, timeout=15)
        _rate_limit()
        if r.status_code != 200:
            return {}
        data = r.json()
        # Format: {"0": {"cik_str": 320193, "ticker": "AAPL", "title": "..."}, ...}
        out = {}
        for v in data.values():
            ticker = (v.get("ticker") or "").strip().upper()
            cik = v.get("cik_str")
            if ticker is not None and cik is not None:
                out[ticker] = str(cik).zfill(10)
        return out
    except Exception as e:
        print(f"  [Cảnh báo] Không tải được company_tickers.json: {e}")
        return {}


def get_cik_from_browse_edgar(ticker):
    """Fallback: lấy CIK từ trang browse-edgar (hỗ trợ ticker quốc tế)."""
    url = (
        "https://www.sec.gov/cgi-bin/browse-edgar"
        f"?action=getcompany&company={ticker}&type={FORM_TYPE}&dateb=&owner=exclude&count=1"
    )
    try:
        r = _session.get(url, timeout=15)
        _rate_limit()
        if r.status_code != 200:
            return None
        match = re.search(r"CIK=(\d+)", r.text)
        if match:
            return match.group(1).zfill(10)
    except Exception as e:
        print(f"  [Lỗi browse-edgar] {e}")
    return None


def get_cik(equity_id, ticker_to_cik):
    """Lấy CIK từ mã cổ phiếu hoặc trả về chính nó nếu đã là CIK (số)."""
    clean = (equity_id or "").strip().upper()
    if not clean:
        return None
    if clean.isdigit():
        return clean.zfill(10)
    if clean in ticker_to_cik:
        return ticker_to_cik[clean]
    return get_cik_from_browse_edgar(equity_id)


def _parse_filings_from_data(data, form_type, amount):
    """Parse danh sách filings từ data JSON (dùng chung cho API và file local)."""
    filings = data.get("filings") or {}
    recent = filings.get("recent") or {}
    forms = recent.get("form") or []
    accessions = recent.get("accessionNumber") or []
    dates = recent.get("filingDate") or []
    result = []
    for i, form in enumerate(forms):
        if (form or "").upper() != form_type.upper():
            continue
        if len(result) >= amount:
            break
        acc = accessions[i] if i < len(accessions) else None
        date = dates[i] if i < len(dates) else ""
        if acc:
            result.append({"accession": acc, "date": date})
    return result


def get_filings(cik, form_type=FORM_TYPE, amount=AMOUNT):
    """Lấy danh sách filings: ưu tiên file local CIK{cik}.json, không có thì gọi API."""
    local_path = os.path.join(OUTPUT_DIR, f"CIK{cik}.json")
    if os.path.isfile(local_path):
        try:
            with open(local_path, encoding="utf-8") as f:
                data = json.load(f)
            result = _parse_filings_from_data(data, form_type, amount)
            if result:
                print(f"  [Dùng file local] {os.path.basename(local_path)} → {len(result)} {form_type}")
            return result
        except Exception as e:
            print(f"  [Cảnh báo] Đọc file local lỗi: {e}")
    url = f"https://data.sec.gov/submissions/CIK{cik}.json"
    try:
        r = _session.get(url, timeout=15)
        _rate_limit()
        if r.status_code != 200:
            return []
        data = r.json()
        return _parse_filings_from_data(data, form_type, amount)
    except Exception as e:
        print(f"  [Lỗi Submissions API] {e}")
        return []


def download_txt_filing(cik, accession, label, output_dir):
    """Tải file TXT đầy đủ của một filing. Accession có dạng 0001193125-15-118890."""
    # Đường dẫn chuẩn: .../data/{cik}/{accession}.txt
    url = f"https://www.sec.gov/Archives/edgar/data/{cik}/{accession}.txt"
    safe_acc = accession.replace("-", "_")
    filename = f"{label}_{safe_acc}.txt"
    filepath = os.path.join(output_dir, filename)
    try:
        r = _session.get(url, timeout=60)
        _rate_limit()
        if r.status_code != 200:
            print(f"    ✗ HTTP {r.status_code}: {filename}")
            return False
        with open(filepath, "w", encoding="utf-8", errors="ignore") as f:
            f.write(r.text)
        print(f"    ✓ {filename} ({len(r.text):,} ký tự)")
        return True
    except Exception as e:
        print(f"    ✗ Lỗi: {filename} — {e}")
        return False


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    if not EQUITY_IDS:
        print("Không có mã nào từ source/companies.csv (kiểm tra đường dẫn hoặc cột Mã CIK (SEC)).")
        return
    print("Đang tải danh sách ticker/CIK từ SEC...")
    ticker_to_cik = get_ticker_to_cik()
    print(f"Bắt đầu xử lý {len(EQUITY_IDS)} mã (từ source/companies.csv): {EQUITY_IDS[:5]}{'...' if len(EQUITY_IDS) > 5 else ''}")
    print("=" * 60)

    success_files = 0
    failed_entities = 0


    for idx, equity_id in enumerate(EQUITY_IDS, 1):
        print(f"\n[{idx}/{len(EQUITY_IDS)}] {equity_id}")

        cik = get_cik(equity_id, ticker_to_cik)
        if not cik:
            print(f"  ✗ Không tìm thấy CIK (SEC không có công ty với mã này; thử ticker US như AAPL, MSFT hoặc nhập CIK 10 chữ số)")
            failed_entities += 1
            continue

        filings = get_filings(cik, form_type=FORM_TYPE, amount=AMOUNT)
        if not filings:
            print(f"  ✗ Không có filing {FORM_TYPE}")
            failed_entities += 1
            continue

        label = equity_id.replace(".", "_").replace("/", "_")
        for f in filings:
            if download_txt_filing(cik, f["accession"], label, OUTPUT_DIR):
                success_files += 1

    print("\n" + "=" * 60)
    print(f"Hoàn thành. Đã tải: {success_files} file TXT. Lỗi: {failed_entities} entity.")


if __name__ == "__main__":
    main()


