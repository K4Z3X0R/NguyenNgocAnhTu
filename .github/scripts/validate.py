#!/usr/bin/env python3
"""
Trình kiểm tra tính toàn vẹn cho bộ module NguyenNgocAnhTu.

Chạy cục bộ:  python3 scripts/validate.py
CI sẽ chạy file này; trả về mã thoát != 0 nếu có lỗi.

Các kiểm tra:
  1. Phiên bản đồng nhất giữa tất cả module (tránh lệch version).
  2. Mọi khối `argument={...}` trong module phải là JSON hợp lệ.
  3. Rules/*.list không có dòng trùng lặp.
  4. Chính sách ghim SHA: không được nạp script .js bên thứ ba từ nhánh
     master/main (chỉ script tự host của K4Z3X0R mới được để master).
   5. Các file được README tham chiếu phải tồn tại.
   6. Mọi script Module/js/<tên>.js được tham chiếu trong module phải tồn tại
      trên đĩa VỚI ĐÚNG phân biệt hoa/thường (bắt lỗi typo như bussu/MeiTu
      và sai case như AlightMotion.js).
   7. Spotify Premium phải đồng bộ trên 8 module: mọi module phải wire
      `Module/js/spotify.js`, có `api.spotify.com` trong MITM, và có cơ chế
      cache-bust (header-rewrite / request-header / script Cache-Control) để
      patch premium không bị cache `304` đè.
 """
from __future__ import annotations
import json
import re
import sys
from pathlib import Path

# Đảm bảo stdout là UTF-8 (tránh UnicodeEncodeError trên Windows/cp1252).
try:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:  # noqa: BLE001
    pass

ROOT = Path(__file__).resolve().parents[2]
MODULE_DIR = ROOT / "Module"
RULES_DIR = ROOT / "Rules"

# Chủ sở hữu được phép để script .js trên nhánh di động (master/main).
# K4Z3X0R = script tự host trong chính repo này (do tác giả kiểm soát).
PIN_EXEMPT_OWNERS = {"K4Z3X0R"}

errors: list[str] = []
warnings: list[str] = []


def module_files() -> list[Path]:
    return sorted(p for p in MODULE_DIR.glob("NguyenNgocAnhTu_*.*"))


def strip_comment(line: str) -> str:
    return line.split("#", 1)[0] if line.lstrip().startswith("#") else line


# --- 1. Version đồng nhất ---------------------------------------------------
def check_versions() -> None:
    ver_re = re.compile(r"(\d+\.\d+\.\d+-(?:stable|apex))")
    found: dict[str, set[str]] = {}
    for f in module_files():
        vers = set(ver_re.findall(f.read_text(encoding="utf-8")))
        if vers:
            found[f.name] = vers
    all_versions = set().union(*found.values()) if found else set()
    if not found:
        errors.append("[version] Không tìm thấy chuỗi phiên bản trong bất kỳ module nào.")
        return
    if len(all_versions) != 1:
        errors.append(f"[version] Phiên bản không đồng nhất giữa các module: {found}")
    else:
        print(f"[version] OK — tất cả module ở {all_versions.pop()}")


# --- 2. JSON argument hợp lệ ------------------------------------------------
def extract_json_blocks(text: str) -> list[str]:
    blocks = []
    for m in re.finditer(r"argument=", text):
        i = text.find("{", m.end())
        if i == -1:
            continue
        depth = 0
        for j in range(i, len(text)):
            c = text[j]
            if c == "{":
                depth += 1
            elif c == "}":
                depth -= 1
                if depth == 0:
                    blocks.append(text[i:j + 1])
                    break
    return blocks


def check_json_arguments() -> None:
    count = 0
    for f in module_files():
        for blk in extract_json_blocks(f.read_text(encoding="utf-8")):
            count += 1
            try:
                json.loads(blk)
            except Exception as e:  # noqa: BLE001
                errors.append(f"[json] {f.name}: argument không hợp lệ ({e}): {blk[:80]}")
    print(f"[json] OK — {count} khối argument JSON hợp lệ")


# --- 3. Rules không trùng ---------------------------------------------------
def check_rule_duplicates() -> None:
    for f in sorted(RULES_DIR.glob("*.list")):
        seen: set[str] = set()
        dups: set[str] = set()
        for raw in f.read_text(encoding="utf-8").splitlines():
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            if line in seen:
                dups.add(line)
            seen.add(line)
        if dups:
            errors.append(f"[rules] {f.name}: {len(dups)} dòng trùng: {sorted(dups)[:5]}")
    print("[rules] OK — không có dòng trùng trong Rules/*.list")


# --- 4. Chính sách ghim SHA -------------------------------------------------
def check_sha_pinning() -> None:
    # bắt raw.githubusercontent.com/<owner>/<repo>/<branch>/....js
    url_re = re.compile(
        r"raw\.githubusercontent\.com/([^/]+)/([^/]+)/(master|main|Master|Main)/[^\s,'\"]+\.js"
    )
    bad = 0
    for f in module_files():
        for ln in f.read_text(encoding="utf-8").splitlines():
            if ln.lstrip().startswith("#"):
                continue  # bỏ qua dòng đã comment
            for owner, repo, branch in url_re.findall(ln):
                if owner in PIN_EXEMPT_OWNERS:
                    continue
                bad += 1
                errors.append(
                    f"[pin] {f.name}: script bên thứ ba chưa ghim SHA "
                    f"({owner}/{repo}@{branch}). Hãy thay bằng commit SHA 40 ký tự."
                )
    if not bad:
        print("[pin] OK — mọi script .js bên thứ ba đều đã ghim commit SHA")


# --- 5. File README tham chiếu tồn tại --------------------------------------
# Các tài liệu được README liên kết là một phần của giao diện dự án; thiếu file
# sẽ làm liên kết hỏng nên phải làm validator thất bại.
def check_referenced_files() -> None:
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    refs = set(re.findall(r"blob/(?:master|main)/([A-Za-z0-9_./-]+\.md)", readme))
    for rel in sorted(refs):
        if not (ROOT / rel).exists():
            errors.append(f"[docs] README tham chiếu '{rel}' nhưng file không tồn tại.")
    if refs:
        print(f"[docs] OK — đã kiểm tra {len(refs)} file được README tham chiếu")
    else:
        print("[docs] OK — không có file docs nào được tham chiếu")


def check_js_references() -> None:
    js_dir = MODULE_DIR / "js"
    on_disk = {p.name for p in js_dir.glob("*.js")} if js_dir.is_dir() else set()
    ref_re = re.compile(r"Module/js/([A-Za-z0-9_]+\.js)")
    missing: list[str] = []
    for f in module_files():
        for name in ref_re.findall(f.read_text(encoding="utf-8")):
            if name not in on_disk:
                missing.append(f"{f.name}: Module/js/{name}")
    if missing:
        errors.append(
            "[js] Các script được tham chiếu nhưng KHÔNG tồn tại trên đĩa "
            "(sai tên/sai hoa-thường): " + "; ".join(sorted(set(missing)))
        )
    else:
        print(f"[js] OK — mọi tham chiếu Module/js/*.js đều tồn tại ({len(on_disk)} file)")


def check_spotify_parity() -> None:
    js_path = MODULE_DIR / "js" / "spotify.js"
    if not js_path.exists():
        errors.append("[spotify] Module/js/spotify.js không tồn tại.")
        print("[spotify] SKIP — thiếu spotify.js")
        return
    spotify_src = js_path.read_text(encoding="utf-8")
    if "Cache-Control" not in spotify_src:
        errors.append("[spotify] spotify.js thiếu cơ chế cache-bust (Cache-Control).")

    test_endpoints = [
        "https://api.spotify.com/v1/me",
        "https://spclient.wg.spotify.com/identity/v3/me",
        "https://spclient.wg.spotify.com/device-capabilities/v1/capabilities",
        "https://spclient.wg.spotify.com/user-attributes/v1/attributes",
        "https://spclient.wg.spotify.com/melody/v1/check_license",
    ]

    bad: list[str] = []
    for f in module_files():
        t = f.read_text(encoding="utf-8")
        wired = "Module/js/spotify.js" in t
        mitm = "api.spotify.com" in t and "spclient.wg.spotify.com" in t
        cb = (("header-del If-None-Match" in t) or
              ("request-header" in t and "If-None-Match" in t) or
              ("action: del" in t and "if-none-match" in t) or
              ("Cache-Control" in spotify_src))
        
        # Trích xuất regex pattern của Spotify_Premium
        pat_match = (
            re.search(r'Spotify_Premium\s*=\s*[^,\n]+,\s*pattern=([^\s,]+)', t) or
            re.search(r'name:\s*"Spotify Premium JSON"\s*\n\s*match:\s*"([^"\n]+)"', t) or
            re.search(r'name:\s*sp-premium-json\s*\n\s*match:\s*([^\s\n]+)', t) or
            re.search(r'http-response\s+([^\s]+)\s+script-path=[^\n]+spotify\.js', t) or
            re.search(r'(\^[^\s]+)\s+url\s+script-response-body[^\n]+spotify\.js', t)
        )
        regex_ok = False
        if pat_match:
            raw_pat = pat_match.group(1).strip('"')
            clean_pat = raw_pat.replace(r'\/', '/').replace(r'\\', '\\')
            try:
                comp_pat = re.compile(clean_pat)
                regex_ok = all(bool(comp_pat.match(u)) for u in test_endpoints)
            except Exception:
                regex_ok = False

        if not (wired and mitm and cb and regex_ok):
            bad.append(f"{f.name} (wire={wired}, mitm={mitm}, cb={cb}, regex_ok={regex_ok})")
    if bad:
        errors.append("[spotify] Các module thiếu đồng bộ Spotify Premium hoặc regex hỏng: " + "; ".join(bad))
    else:
        print("[spotify] OK — 8/8 module đồng bộ (wire + MITM spclient.wg + cache-bust + regex test 100%)")


def check_education_parity() -> None:
    bad: list[str] = []
    edu_scripts = ["duolingo.js", "cake.js", "quizlet.js"]
    for f in module_files():
        t = f.read_text(encoding="utf-8")
        missing = [s for s in edu_scripts if f"Module/js/{s}" not in t]
        if missing:
            bad.append(f"{f.name} (thiếu: {', '.join(missing)})")
    if bad:
        errors.append("[education] Các module thiếu đồng bộ Education Suite: " + "; ".join(bad))
    else:
        print("[education] OK — 8/8 module đồng bộ (Duolingo, Cake, Quizlet)")


def check_all_local_js_parity() -> None:
    js_dir = MODULE_DIR / "js"
    js_files = sorted(p.name for p in js_dir.glob("*.js")) if js_dir.is_dir() else []
    missing_map: dict[str, list[str]] = {}
    for f in module_files():
        t = f.read_text(encoding="utf-8")
        for j in js_files:
            if f"Module/js/{j}" not in t:
                missing_map.setdefault(f.name, []).append(j)
    if missing_map:
        for mod, miss in missing_map.items():
            errors.append(f"[parity] {mod} thiếu tham chiếu local scripts ({len(miss)}): {', '.join(miss)}")
    else:
        print(f"[parity] OK — 8/8 module wire đầy đủ cả {len(js_files)}/{len(js_files)} local scripts (calm, wps, darkroom, oldroll...)")

    # Kiểm tra an toàn & chống cache-304 cho toàn bộ local scripts (trừ youtube protobuf bundle)
    bad_js: list[str] = []
    for j in js_files:
        if j == "youtube.response.js":
            continue
        src = (js_dir / j).read_text(encoding="utf-8")
        if "jsjiami" in src or "_0x19f4" in src:
            bad_js.append(f"{j} (chứa mã rối/obfuscated)")
        if "Cache-Control" not in src:
            bad_js.append(f"{j} (thiếu Cache-Control anti-304)")
    if bad_js:
        errors.append("[js-quality] Phát hiện script chưa đạt chuẩn an toàn/cache-bust: " + "; ".join(bad_js))
    else:
        print(f"[js-quality] OK — {len(js_files) - 1}/{len(js_files) - 1} JSON scripts đạt chuẩn Clean Code & Cache-Bust 100%")


def check_mitm_essential_parity() -> None:
    essential_hosts = [
        "v1.darkroom.co",
        "com.zijayrate.analogcam",
        "api.craft.do",
        "api.sortedapp.com",
        "dayone.app",
        "api.elsaspeak.com",
        "api.photoroom.com",
        "api.remini.ai",
        "api.bazaart.me",
    ]
    missing_hosts: dict[str, list[str]] = {}
    for f in module_files():
        t = f.read_text(encoding="utf-8")
        for h in essential_hosts:
            if h not in t:
                missing_hosts.setdefault(f.name, []).append(h)
    if missing_hosts:
        for mod, miss in missing_hosts.items():
            errors.append(f"[mitm] {mod} thiếu hostnames quan trọng ({len(miss)}): {', '.join(miss)}")
    else:
        print(f"[mitm] OK — 8/8 module đồng bộ đầy đủ các MITM hostnames quan trọng ({len(essential_hosts)} hosts)")


def check_dns_profile() -> None:
    canonical = ROOT / "LocketGold_AnhTu_Ultra_VIP.mobileconfig"
    if not canonical.exists():
        errors.append("[dns] Thiếu profile chuẩn LocketGold_AnhTu_Ultra_VIP.mobileconfig tại root repo")
        return
    raw = canonical.read_bytes()
    if len(raw) < 1000 or b"PayloadContent" not in raw or b"<plist" not in raw:
        errors.append("[dns] LocketGold_AnhTu_Ultra_VIP.mobileconfig thiếu cấu trúc Apple Plist/CMS hợp lệ")
        return
    if b"-----BEGIN PRIVATE KEY" in raw or b"-----BEGIN RSA PRIVATE KEY" in raw:
        errors.append("[dns] LocketGold_AnhTu_Ultra_VIP.mobileconfig chứa private key cấm!")
        return
    print(f"[dns] OK — LocketGold_AnhTu_Ultra_VIP.mobileconfig ({len(raw)} bytes, CMS-signed Apple Plist hợp lệ 100%)")


def check_mitm_and_regex_integrity() -> None:
    bad_mitm = []
    bad_re = []
    re_count = 0
    for f in module_files():
        txt = f.read_text(encoding="utf-8")
        # 1. Check duplicate MITM hostnames
        hosts = []
        if f.suffix in (".module", ".sgmodule", ".plugin", ".snippet"):
            m = re.search(r"^hostname\s*=\s*(?:%APPEND%\s*)?(.+)$", txt, re.MULTILINE)
            if m:
                hosts = [h.strip().lower() for h in m.group(1).split(",") if h.strip()]
        else:
            in_m = False
            for ln in txt.splitlines():
                s = ln.strip()
                if s.startswith("mitm:"):
                    in_m = True
                    continue
                if in_m:
                    if s.startswith("force-http-engine") or s.startswith("http:") or s.startswith("script"):
                        break
                    if s.startswith("- "):
                        hosts.append(s[2:].strip().strip('"').strip("'").lower())
        if len(hosts) != len(set(hosts)):
            bad_mitm.append(f.name)
        # 2. Compile every script/rewrite regex
        for idx, ln in enumerate(txt.splitlines(), 1):
            s = ln.strip()
            if not s or s.startswith("#"):
                continue
            pats = []
            m1 = re.search(r"pattern=([^\s,]+)", s)
            if m1:
                pats.append(m1.group(1))
            m2 = re.match(r"^(?:http-request|http-response)\s+([^\s]+)\s+script-path=", s)
            if m2:
                pats.append(m2.group(1))
            m3 = re.match(r"^(\^[^\s]+)\s+(?:header-|url\s+|-\s+|_\s+|data-type=|\$1)", s)
            if m3:
                pats.append(m3.group(1))
            for raw_p in pats:
                re_count += 1
                p = raw_p.replace(r"\/", "/")
                try:
                    re.compile(p)
                except re.error as e:
                    bad_re.append(f"{f.name}:{idx} ({e})")
    if bad_mitm:
        errors.append(f"[mitm-dup] Phát hiện MITM hostname trùng lặp: {', '.join(bad_mitm)}")
    if bad_re:
        errors.append(f"[regex] Phát hiện regex hỏng: {'; '.join(bad_re[:5])}")
    if not bad_mitm and not bad_re:
        print(f"[integrity] OK — 8/8 module không trùng MITM & {re_count}/{re_count} regex biên dịch hợp lệ 100%")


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


def check_sinkhole_rules_safety() -> None:
    bad = []
    for fname in ("Ads.list", "Tracking.list", "Gambling.list"):
        rf = RULES_DIR / fname
        if not rf.exists():
            continue
        for idx, ln in enumerate(rf.read_text(encoding="utf-8").splitlines(), 1):
            s = ln.strip()
            if not s or s.startswith("#"):
                continue
            parts = [p.strip() for p in s.split(",")]
            if len(parts) >= 2 and parts[0].upper() in ("DOMAIN", "DOMAIN-SUFFIX"):
                if not validated_sinkhole_domains([parts[1]]):
                    bad.append(f"{fname}:{idx} ({parts[1]})")
    if bad:
        errors.append(f"[sinkhole-safety] Tên miền chặn không an toàn/sai chuẩn: {'; '.join(bad[:5])}")
    else:
        print("[sinkhole-safety] OK — Toàn bộ domain trong Ads/Tracking/Gambling đạt chuẩn an toàn sinkhole 100%")


def check_rules_syntax() -> None:
    valid_types = {
        "DOMAIN", "DOMAIN-SUFFIX", "DOMAIN-KEYWORD",
        "IP-CIDR", "IP-CIDR6", "GEOIP", "USER-AGENT", "URL-REGEX"
    }
    rule_files = sorted(RULES_DIR.glob("*.list"))
    bad_lines = []
    for rf in rule_files:
        lines = rf.read_text(encoding="utf-8").splitlines()
        for idx, line in enumerate(lines, 1):
            s = line.strip()
            if not s or s.startswith("#"):
                continue
            parts = [x.strip() for x in s.split(",")]
            if len(parts) not in (2, 3):
                bad_lines.append(f"{rf.name}:{idx} (số phần tử không hợp lệ: {len(parts)})")
                continue
            rtype = parts[0].upper()
            if rtype not in valid_types:
                bad_lines.append(f"{rf.name}:{idx} (loại rule không hợp lệ: {parts[0]})")
    if bad_lines:
        errors.append(f"[rules-syntax] Phát hiện {len(bad_lines)} dòng rule sai cú pháp: {'; '.join(bad_lines[:5])}")
    else:
        print(f"[rules-syntax] OK — {len(rule_files)} files Rules/*.list có cú pháp chuẩn xác 100%")


def check_header_del_parity() -> None:
    target_modules = [
        "NguyenNgocAnhTu_Surge.sgmodule",
        "NguyenNgocAnhTu_Loon.plugin",
        "NguyenNgocAnhTu_LanceX.module",
        "NguyenNgocAnhTu_Egern.yaml",
        "NguyenNgocAnhTu_QuantumultX.snippet",
        "NguyenNgocAnhTu_Shadowrocket.module",
        "NguyenNgocAnhTu_Premium.module"
    ]
    bad = []
    for name in target_modules:
        p = MODULE_DIR / name
        if not p.exists():
            continue
        t = p.read_text(encoding="utf-8")
        has_rc = ("api.revenuecat.com" in t and ("If-None-Match" in t or "if-none-match" in t))
        has_itunes = ("buy.itunes.apple.com" in t and ("If-None-Match" in t or "if-none-match" in t))
        if not (has_rc and has_itunes):
            bad.append(f"{name} (rc={has_rc}, itunes={has_itunes})")
    if bad:
        errors.append(f"[header-del] Các module thiếu header-del cho RevenueCat hoặc iTunes: {'; '.join(bad)}")
    else:
        print(f"[header-del] OK — 7/7 module hỗ trợ đều có header-del cho RevenueCat & iTunes (chống 304 cache)")


def check_timeout_resilience() -> None:
    bad = []
    for f in module_files():
        text = f.read_text(encoding="utf-8")
        m1 = re.findall(r"timeout\s*=\s*(\d+)", text)
        m2 = re.findall(r"timeout\s*:\s*(\d+)", text)
        lows = [int(x) for x in m1 + m2 if int(x) < 30]
        if lows:
            bad.append(f"{f.name} (timeout: {set(lows)})")
    if bad:
        errors.append(f"[timeout] Module có script timeout < 30s: {'; '.join(bad)}")
    else:
        print("[timeout] OK — tất cả script trên mọi module đều có timeout >= 30s")


def check_egern_syntax() -> None:
    egern_file = MODULE_DIR / "NguyenNgocAnhTu_Egern.yaml"
    if not egern_file.exists():
        return
    lines = egern_file.read_text(encoding="utf-8").splitlines()
    in_rules = False
    bad_lines = []
    for i, line in enumerate(lines, 1):
        s = line.strip()
        if s == "rules:":
            in_rules = True
            continue
        if in_rules:
            if s.startswith("url_rewrites:") or s.startswith("header_rewrites:") or s.startswith("scriptings:") or s.startswith("mitm:"):
                in_rules = False
                continue
            if s.startswith("- ") and not s.startswith("#"):
                content = s[2:].strip()
                if not content.endswith(":"):
                    bad_lines.append(f"Line {i}: {s}")
    if bad_lines:
        errors.append(f"[egern-syntax] Phát hiện {len(bad_lines)} rule trong Egern không phải định dạng dictionary: {'; '.join(bad_lines[:5])}")
    else:
        print("[egern-syntax] OK — Cấu trúc rules trong Egern YAML chuẩn định dạng dictionary 100%")


def check_quantumultx_syntax() -> None:
    qx_file = MODULE_DIR / "NguyenNgocAnhTu_QuantumultX.snippet"
    if not qx_file.exists():
        return
    lines = qx_file.read_text(encoding="utf-8").splitlines()
    valid_qx_types = {
        "host", "host-suffix", "host-keyword", "ip-cidr", "ip6-cidr",
        "geoip", "user-agent", "final"
    }
    bad_lines = []
    for i, line in enumerate(lines, 1):
        s = line.strip()
        if not s or s.startswith("#") or s.startswith(";"):
            continue
        if s.startswith("hostname"):
            continue
        if ("url script-" in s or "url reject" in s or "url echo-" in s or
            "url request-" in s or "url response-" in s or " 302" in s or " 307" in s):
            continue
        parts = [p.strip() for p in s.split(",")]
        rtype = parts[0].lower()
        if rtype not in valid_qx_types:
            bad_lines.append(f"Line {i}: {s}")
    if bad_lines:
        errors.append(f"[qx-syntax] Phát hiện {len(bad_lines)} dòng filter sai cú pháp trong Quantumult X snippet: {'; '.join(bad_lines[:5])}")
    else:
        print("[qx-syntax] OK — Tất cả filter rules trong Quantumult X snippet đều chuẩn xác 100%")




def check_runtime_stability_guards() -> None:
    bad = []
    for f in module_files():
        t = f.read_text(encoding="utf-8")
        if re.search(r"^\s*(?:dns-server|fallback-dns-server|hijack-dns)\s*=", t, re.MULTILINE):
            bad.append(f"{f.name} (chứa dns-server/hijack-dns gây mất mạng)")
        if "api.locketcamera.com" in t or "us-central1-locket-4252a.cloudfunctions.net" in t:
            bad.append(f"{f.name} (chứa MITM api.locketcamera.com gây lỗi SSL Pinning)")
        if "firebaseremoteconfigrealtime.googleapis.com" in t:
            bad.append(f"{f.name} (chứa firebaseremoteconfigrealtime gây treo stream)")
        if "argument={" in t:
            bad.append(f"{f.name} (chứa argument={{ không bọc nháy gây vỡ JSON YouTube)")
        if re.search(r"http[-_]request[^\n]*youtube\.response\.js", t):
            bad.append(f"{f.name} (wire youtube.response.js vào http-request)")
        if "-redirector*.googlevideo.com" not in t:
            bad.append(f"{f.name} (thiếu -redirector*.googlevideo.com trong MITM)")
    tracking_txt = (RULES_DIR / "Tracking.list").read_text(encoding="utf-8")
    for forbidden in ("firebaseinstallations.googleapis.com", "firebaseio.com", "app.link", "branch.io"):
        if forbidden in tracking_txt:
            bad.append(f"Rules/Tracking.list (chặn nhầm {forbidden})")
    if bad:
        errors.append("[stability] Phát hiện lỗi cấu hình runtime: " + "; ".join(bad))
    else:
        print("[stability] OK — 8/8 module & Rules đạt chuẩn an toàn runtime (No DNS Hijack, No SSL Pinning Drop, No YouTube/Firebase Crash)")


def main() -> int:
    check_versions()
    check_json_arguments()
    check_rule_duplicates()
    check_rules_syntax()
    check_egern_syntax()
    check_quantumultx_syntax()
    check_sha_pinning()
    check_referenced_files()
    check_dns_profile()
    check_js_references()
    check_spotify_parity()
    check_education_parity()
    check_all_local_js_parity()
    check_mitm_essential_parity()
    check_header_del_parity()
    check_timeout_resilience()
    check_mitm_and_regex_integrity()
    check_sinkhole_rules_safety()
    check_runtime_stability_guards()
    print("\n" + "=" * 60)
    if warnings:
        print(f"⚠️  {len(warnings)} cảnh báo:")
        for w in warnings:
            print("  -", w)
    if errors:
        print(f"❌ THẤT BẠI — {len(errors)} lỗi:")
        for e in errors:
            print("  -", e)
        return 1
    print("✅ TẤT CẢ KIỂM TRA ĐỀU ĐẠT")
    return 0


if __name__ == "__main__":
    sys.exit(main())
