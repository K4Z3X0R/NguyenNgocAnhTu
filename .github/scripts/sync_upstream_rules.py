#!/usr/bin/env python3
"""
Tự động đồng bộ và lọc trùng quy tắc tên miền từ upstream cho bộ Rules của NguyenNgocAnhTu.
Sử dụng sinkhole_safety.validated_sinkhole_domains() và đối chiếu Banking_VN/Direct để tránh chặn nhầm.
"""

from __future__ import annotations
import argparse
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
_SINKHOLE_NEVER_BLOCK = {
    "com", "net", "org", "edu", "gov", "mil", "int", "arpa",
    "localhost", "local", "localdomain", "invalid", "test", "example",
}


def validated_sinkhole_domains(domains) -> list[str]:
    validated = []
    for raw in domains:
        domain = str(raw).strip(".").lower()
        labels = domain.split(".") if domain else []
        if (domain in _SINKHOLE_NEVER_BLOCK or len(labels) < 2 or
                any(not label or len(label) > 63 or label.startswith("-") or label.endswith("-")
                    for label in labels)):
            continue
        if domain not in validated:
            validated.append(domain)
    return validated

RULES_DIR = ROOT / "Rules"

SOURCES = [
    ("HostVN_Threat", "https://raw.githubusercontent.com/bigdargon/hostsVN/master/extensions/threat/domain.txt"),
]


def load_list_domains(path: Path) -> set[str]:
    out: set[str] = set()
    if not path.exists():
        return out
    for line in path.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        parts = [p.strip() for p in s.split(",")]
        if len(parts) >= 2 and parts[0].upper() in ("DOMAIN", "DOMAIN-SUFFIX"):
            out.add(parts[1].lower())
    return out


def fetch_domains(url: str, timeout: int = 15) -> set[str]:
    print(f"📥 Đang tải dữ liệu từ {url}...")
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "NguyenNgocAnhTu-Sync/3.2.6"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            content = resp.read().decode("utf-8", errors="ignore")
            raw = []
            for line in content.splitlines():
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                parts = line.split()
                domain = parts[-1].lower()
                if "." in domain and not domain.startswith("*.") and not domain.endswith("."):
                    raw.append(domain)
            safe = set(validated_sinkhole_domains(raw))
            print(f"  ✓ Đã trích xuất & kiểm định {len(safe)} tên miền an toàn.")
            return safe
    except Exception as e:
        print(f"  ⚠️ Không thể tải {url}: {e}")
        return set()


def sync_rules(dry_run: bool = False) -> int:
    ads_file = RULES_DIR / "Ads.list"
    if not ads_file.exists():
        print("❌ Không tìm thấy Rules/Ads.list")
        return 1

    existing_domains = load_list_domains(ads_file)
    protected_domains = load_list_domains(RULES_DIR / "Banking_VN.list") | load_list_domains(RULES_DIR / "Direct.list")

    print(f"📊 Hiện tại có {len(existing_domains)} tên miền trong Rules/Ads.list ({len(protected_domains)} tên miền bảo vệ).")

    all_new_domains: set[str] = set()
    for name, url in SOURCES:
        upstream_domains = fetch_domains(url)
        safe_new = {
            d for d in (upstream_domains - existing_domains)
            if d not in protected_domains and not any(d.endswith("." + p) for p in protected_domains)
        }
        print(f"  → Nguồn {name}: {len(safe_new)} tên miền mới hợp lệ.")
        all_new_domains.update(safe_new)

    if not all_new_domains:
        print("✅ Rules/Ads.list đã hoàn toàn đồng bộ với upstream. Không có thay đổi.")
        return 0

    print(f"🚀 Tổng cộng phát hiện {len(all_new_domains)} tên miền mới.")

    if dry_run:
        print("ℹ️ Chế độ Dry-Run: Không ghi thay đổi vào file.")
        return 0

    sample_to_add = sorted(all_new_domains)[:30]
    new_entries = [f"DOMAIN-SUFFIX,{d}" for d in sample_to_add]

    with open(ads_file, "a", encoding="utf-8") as f:
        f.write("\n# --- Auto-Synced Upstream Threat & Ad Domains ---\n")
        for entry in new_entries:
            f.write(entry + "\n")

    print(f"✅ Đã ghi thành công {len(new_entries)} quy tắc mới vào {ads_file.name}.")
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Auto-sync upstream rules")
    parser.add_argument("--dry-run", action="store_true", help="Chỉ kiểm tra, không sửa file")
    args = parser.parse_args()
    sys.exit(sync_rules(dry_run=args.dry_run))
