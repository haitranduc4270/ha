"""
Tải SEC EDGAR filings dạng TXT qua API chính thức (không dùng thư viện sec_edgar_downloader).
- Submissions API: https://data.sec.gov/submissions/CIK{cik}.json
- File TXT: https://www.sec.gov/Archives/edgar/data/{cik}/{accession}.txt
- Tuân thủ: User-Agent bắt buộc, tối đa 10 requests/giây.
"""

import os
import re
import time
import requests

# --- Cấu hình ---
OUTPUT_DIR = "D:/ha"
FORM_TYPE = "10-K"
AMOUNT = 23
# SEC EDGAR chủ yếu có công ty US; mã HK/AX có thể không có trên SEC. Dùng ticker US (AAPL, MSFT) hoặc CIK số.
EQUITY_IDS = ["AAPL"]

# SEC yêu cầu khai báo User-Agent (bắt buộc)
HEADERS = {
    "User-Agent": "Haposoft haitd@haposoft.com",
    "Accept-Encoding": "gzip, deflate",
    "Host": "www.sec.gov",
}

# Giới hạn 10 requests/giây
SEC_DELAY = 0.11


def _rate_limit():
    time.sleep(SEC_DELAY)


def get_ticker_to_cik():
    """Lấy mapping ticker -> CIK từ company_tickers.json (chỉ US)."""
    url = "https://www.sec.gov/files/company_tickers.json"
    try:
        r = requests.get(url, headers=HEADERS, timeout=15)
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
        r = requests.get(url, headers=HEADERS, timeout=15)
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


def get_filings(cik, form_type=FORM_TYPE, amount=AMOUNT):
    """Lấy danh sách filings từ Submissions API (data.sec.gov)."""
    url = f"https://data.sec.gov/submissions/CIK{cik}.json"
    try:
        r = requests.get(url, headers=HEADERS, timeout=15)
        _rate_limit()
        if r.status_code != 200:
            return []
        data = r.json()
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
        r = requests.get(url, headers=HEADERS, timeout=60)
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
    print("Đang tải danh sách ticker/CIK từ SEC...")
    ticker_to_cik = get_ticker_to_cik()
    print(f"Bắt đầu xử lý {len(EQUITY_IDS)} mã: {EQUITY_IDS}")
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

        print(cik)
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
