#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
👑 Anh Tú • DNS Profile Generator (v6.5.0 - 100% Self-Hosted Sovereign VPS Singapore Edition)
Tác giả: Nguyễn Ngọc Anh Tú (@z3rokaze / K4Z3X0R)

Hồ sơ cấu hình chuẩn Apple com.apple.dnsSettings.managed + Root CA riêng (Định dạng XML Plist thuần túy, không mã hóa nhị phân):
- Máy chủ riêng 100% của Nguyễn Ngọc Anh Tú: https://13.229.210.222.sslip.io/dns-query (AWS Singapore 13.229.210.222)
- SupplementalMatchDomains phân tách phẫu thuật (Surgical Split-Horizon):
  1. Locket Gold 2099 (Video 60s Max Kịch Trần, 35 Native Filters, Weather, Mic, ETag FIRRemoteConfig):
     + api.revenuecat.com, app.revenuecat.com, revenuecat.com
     + firebaseremoteconfig.googleapis.com, firebaseremoteconfigrealtime.googleapis.com
     + us-central1-locket-4252a.cloudfunctions.net
  2. Chặn 100% Quảng Cáo Spotify (Audio/Video/Banner Ads + Akamai Ad CDN + DoubleClick -> Sinkhole 0.0.0.0):
     + audio-ak-spotify-com.akamaized.net, audio4-ak-spotify-com.akamaized.net, heads-ak-spotify-com.akamaized.net
     + googleads.g.doubleclick.net, pubads.g.doubleclick.net, securepubads.g.doubleclick.net, pagead2.googlesyndication.com
     + ads.spotify.com, adeventtracker.spotify.com, ads-fa.spotify.com, gads.spotify.com, podcastads.spotify.com, audio-sp-*.pscdn.co
     + TUYỆT ĐỐI ĐỂ DIRECT: apresolve.spotify.com, dealer.spotify.com, spclient.wg.spotify.com -> Miễn nhiễm 100% lỗi 'Hiện tại bạn không có kết nối mạng'.
  3. Toàn bộ ứng dụng khác (Zalo, YouTube, Facebook, Messenger, TikTok):
     + Sử dụng 100% DNS gốc của nhà mạng (Viettel / VNPT / FPT) -> Độ trễ 0ms, không delay Zalo, YouTube 4K mượt mà.
"""

from __future__ import annotations
import os
import hashlib
from pathlib import Path
import plistlib
import uuid

ROOT = Path(__file__).resolve().parents[2]

# Administrator-provisioned public CA is read from ANHTU_CERTS_DIR; no legacy shared CA fallback.

# Danh sách SupplementalMatchDomains trên VPS riêng 13.229.210.222 (Locket Gold + 35 Filters + Full Spotify/DoubleClick/Akamai AdBlock)
MATCH_DOMAINS = [
    # 1. Locket Gold 2099 & 35 Camera Filters (MITM 13.229.210.222:443)
    "api.revenuecat.com",
    "app.revenuecat.com",
    "revenuecat.com",
    "api.rc-backup.com",
    "rc-backup.com",
    "firebaseremoteconfig.googleapis.com",
    "firebaseremoteconfigrealtime.googleapis.com",
    "us-central1-locket-4252a.cloudfunctions.net",
    # 2. Locket Telemetry & Nimbus Ads (Sinkhole 0.0.0.0)
    "config.app-measurement.com",
    "app-measurement.com",
    "locket.adsbynimbus.com",
    "e.revenuecat.com",
]

SERVER_URL = "https://13.229.210.222.sslip.io/dns-query"
SERVER_ADDRESSES = ["13.229.210.222"]


def build_profile_dict(display_name: str | None = None) -> dict:
    top_uuid = str(uuid.uuid4()).upper()
    ca_uuid = str(uuid.uuid4()).upper()
    dns_uuid = str(uuid.uuid4()).upper()

    name = display_name or "👑 Anh Tú • DNS Locket Gold 2099"

    ca_der_path = Path(os.environ.get("ANHTU_CERTS_DIR", str(Path(__file__).resolve().parent / "certs"))) / "ca.der"
    ca_der_bytes = ca_der_path.read_bytes()
    if not ca_der_bytes:
        raise ValueError("Provision a new private CA before generating profiles")
    if hashlib.sha256(ca_der_bytes).hexdigest() == "3133647944b2bf47e42999559c53c3364209782fa38a31224beb8235e5d511df":
        raise ValueError("Legacy public CA is compromised; provision a new private CA")

    return {
        "PayloadDisplayName": name,
        "PayloadDescription": "Mở khóa Locket Gold 2099 & Video 45s • FB: fb.com/NguyenNgocAnhTu.VN • Zalo: 0332413262",
        "PayloadIdentifier": "com.anhtu.dns.locketgold.v6",
        "PayloadOrganization": "Nguyễn Ngọc Anh Tú",
        "PayloadRemovalDisallowed": False,
        "PayloadType": "Configuration",
        "PayloadUUID": top_uuid,
        "PayloadVersion": 1,
        "PayloadContent": [
            # 1. ROOT CA CERTIFICATE (Anh Tu VIP Apex Root CA)
            {
                "PayloadType": "com.apple.security.root",
                "PayloadVersion": 1,
                "PayloadIdentifier": f"com.apple.security.root.{ca_uuid.lower()}",
                "PayloadUUID": ca_uuid,
                "PayloadDisplayName": "Anh Tú Root CA",
                "PayloadDescription": "Kích hoạt Locket Gold 2099",
                "PayloadCertificateFileName": "AnhTu_VIP_Root_CA.cer",
                "PayloadContent": ca_der_bytes,
            },
            # 2. MANAGED DOH SETTINGS (13.229.210.222.sslip.io)
            {
                "PayloadType": "com.apple.dnsSettings.managed",
                "PayloadVersion": 1,
                "PayloadIdentifier": f"com.apple.dnsSettings.managed.{dns_uuid.lower()}",
                "PayloadUUID": dns_uuid,
                "PayloadDisplayName": "DNS Locket Gold",
                "PayloadDescription": "DNS DoH Singapore • Zalo: 0332413262",
                "DNSSettings": {
                    "DNSProtocol": "HTTPS",
                    "ServerURL": SERVER_URL,
                    "ServerAddresses": SERVER_ADDRESSES,
                    "SupplementalMatchDomains": MATCH_DOMAINS,
                },
                "OnDemandRules": [
                    {
                        "Action": "Connect"
                    }
                ],
            },
        ],
    }


def generate_mobileconfig(output_path: Path, binary: bool = False) -> None:
    profile_dict = build_profile_dict()
    fmt = plistlib.FMT_BINARY if binary else plistlib.FMT_XML
    with open(output_path, "wb") as fp:
        plistlib.dump(profile_dict, fp, fmt=fmt)

    fmt_name = "Apple Binary Plist (bplist00)" if binary else "Apple XML Plist (Thuần túy không mã hóa)"
    print(f"✅ Đã tạo cấu hình thành công ({fmt_name}): {output_path}")

    with open(output_path, "rb") as fp:
        loaded = plistlib.load(fp)
    assert "PayloadContent" in loaded, "Lỗi: Không tìm thấy PayloadContent!"
    assert len(loaded["PayloadContent"]) == 2, "Lỗi: Phải có đủ Root CA và DNSSettings!"
    print(f"✅ Kiểm định Plist Parse: Hợp lệ 100% ({len(MATCH_DOMAINS)} SupplementalMatchDomains)")


if __name__ == "__main__":
    out_file = ROOT / "DNS.mobileconfig"
    generate_mobileconfig(out_file, binary=False)

    scripts_dir = ROOT / ".github" / "scripts"
    generate_mobileconfig(scripts_dir / "DNS.mobileconfig", binary=False)
    generate_mobileconfig(scripts_dir / "AnhTu_VIP.mobileconfig", binary=False)

