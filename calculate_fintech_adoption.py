import json
import os
import pandas as pd

# 4 nhóm: mỗi từ khóa gốc có danh sách biến thể (lowercase). Match bất kỳ biến thể nào, gộp count theo từ khóa gốc.
AI_KEYWORDS = {
    "artificial intelligence": ["artificial intelligence", "ai", "artificial intelligent"],
    "robot": ["robot", "robots", "robotic", "robotics", "automation", "automated"],
    "machine learning": ["machine learning", "ml", "machine-learning", "machinelearn"],
    "deep learning": ["deep learning", "deep-learning", "neural network", "neural networks"],
    "face recognition": ["face recognition", "facial recognition"],
    "biometric identification": ["biometric identification", "biometric", "biometrics", "biometric authentication"],
    "voice identification": ["voice identification", "voice recognition", "voice biometric", "speech recognition"],
    "intelligent risk control": ["intelligent risk control", "risk control", "intelligent risk", "automated risk"],
    "natural language processing": ["natural language processing", "nlp", "natural language", "language processing"],
}
BLOCKCHAIN_KEYWORDS = {
    "block chain": ["block chain", "blockchain", "block-chain", "block chain technology"],
    "internet of things": ["internet of things", "iot", "internet of thing", "connected devices"],
    "quantum communication": ["quantum communication", "quantum communications", "quantum computing", "quantum"],
}
CLOUD_KEYWORDS = {
    "cloud computing": ["cloud computing", "cloud", "cloud-based", "cloud based", "cloud computing services"],
    "financial cloud": ["financial cloud", "finance cloud", "banking cloud"],
    "private cloud": ["private cloud", "private cloud computing"],
    "cloud services": ["cloud services", "cloud service", "cloud hosting"],
    "cloud platform": ["cloud platform", "cloud platforms", "cloud infrastructure"],
    "distributed": ["distributed", "distributed computing", "distributed system", "distributed systems"],
}
BIG_DATA_KEYWORDS = {
    "big data analytics": ["big data analytics", "big data analysis", "data analytics", "big data"],
    "big data services": ["big data services", "big data service", "data services"],
    "big data technology": ["big data technology", "big data technologies", "data technology"],
    "big data models": ["big data models", "big data model", "data models"],
    "big data mining": ["big data mining", "data mining", "big data mine"],
    "data warehousing": ["data warehousing", "data warehouse", "data warehouses", "warehousing"],
    "digital marketing": ["digital marketing", "digital market", "online marketing", "digital advertisement"],
}

KEYWORD_GROUPS = {
    "AI_ratio": AI_KEYWORDS,
    "Blockchain_ratio": BLOCKCHAIN_KEYWORDS,
    "Cloud_ratio": CLOUD_KEYWORDS,
    "Big_data_ratio": BIG_DATA_KEYWORDS,
}


def _build_variant_maps():
    """Tạo set tất cả biến thể và map variant -> từ khóa gốc (canonical)."""
    all_variants = {}
    for group_name, canon_to_variants in KEYWORD_GROUPS.items():
        all_variants[group_name] = set()
        for canon, variants in canon_to_variants.items():
            for v in variants:
                v_lower = v.strip().lower()
                all_variants[group_name].add(v_lower)
    # variant -> (group_name, canonical)
    variant_to_canon = {}
    for group_name, canon_to_variants in KEYWORD_GROUPS.items():
        for canon, variants in canon_to_variants.items():
            for v in variants:
                variant_to_canon[v.strip().lower()] = (group_name, canon)
    return all_variants, variant_to_canon


_VARIANT_SETS, _VARIANT_TO_CANON = _build_variant_maps()


def calculate_fintech_adoption(report_metadata, bow_dir="bow_csv"):
    """
    Tính 4 tỉ lệ: AI_ratio, Blockchain_ratio, Cloud_ratio, Big_data_ratio.
    Mỗi ratio = (số lượng từ khóa thuộc nhóm) / (tổng số lượng từ khóa trong tất cả).
    Text được chuyển lower trước khi tính.
    Trả về list dict: mỗi dict có metadata báo cáo + ratios + keyword_matches (keyword nào match, count bao nhiêu).
    """
    rows = []
    meta_cols = [c for c in report_metadata.columns]

    n = len(report_metadata)
    for i, (_, row) in enumerate(report_metadata.iterrows(), 1):
        txt_filename = row["filename"]
        bow_filename = txt_filename.replace(".txt", ".bow.csv")
        bow_path = os.path.join(bow_dir, bow_filename)

        # Thông tin báo cáo (tất cả cột metadata)
        record = {c: row[c] for c in meta_cols}
        record["AI_ratio"] = 0.0
        record["Blockchain_ratio"] = 0.0
        record["Cloud_ratio"] = 0.0
        record["Big_data_ratio"] = 0.0
        record["keyword_matches"] = {
            "AI_ratio": [],
            "Blockchain_ratio": [],
            "Cloud_ratio": [],
            "Big_data_ratio": [],
        }

        if os.path.exists(bow_path):
            bow = pd.read_csv(bow_path)
            bow["word"] = bow["word"].astype(str).str.strip().str.lower()

            group_counts = {}
            for group_name in KEYWORD_GROUPS:
                variant_set = _VARIANT_SETS[group_name]
                mask = bow["word"].isin(variant_set)
                matched = bow.loc[mask, ["word", "count"]]
                group_counts[group_name] = matched["count"].sum()
                # Gộp count theo từ khóa gốc (canonical): nhiều biến thể cùng 1 keyword -> 1 dòng
                canon_counts = {}
                for w, c in matched.to_numpy():
                    _, canon = _VARIANT_TO_CANON.get(w, (None, w))
                    canon_counts[canon] = canon_counts.get(canon, 0) + int(c)
                record["keyword_matches"][group_name] = [
                    {"keyword": canon, "count": cnt}
                    for canon, cnt in sorted(canon_counts.items())
                ]

            total = sum(group_counts.values())
            if total > 0:
                record["AI_ratio"] = round(group_counts["AI_ratio"] / total, 6)
                record["Blockchain_ratio"] = round(group_counts["Blockchain_ratio"] / total, 6)
                record["Cloud_ratio"] = round(group_counts["Cloud_ratio"] / total, 6)
                record["Big_data_ratio"] = round(group_counts["Big_data_ratio"] / total, 6)

        rows.append(record)

        print(f"[{i}/{n}] {txt_filename}", record["AI_ratio"], record["Blockchain_ratio"], record["Cloud_ratio"], record["Big_data_ratio"])
    return rows


if __name__ == "__main__":
    report_metadata = pd.read_csv("source/report_metadata.csv")

    result = calculate_fintech_adoption(
        report_metadata,
        bow_dir="bow_csv",
    )

    with open("result.json", "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(f"Đã ghi {len(result)} báo cáo vào result.json")
