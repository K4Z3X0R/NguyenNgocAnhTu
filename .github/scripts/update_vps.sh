#!/usr/bin/env bash
# ==============================================================================
# 👑 Anh Tú • Apex VPS Server One-Click Updater & Self-Healing Engine (v5.0.0)
# Tác giả: Nguyễn Ngọc Anh Tú (@z3rokaze / K4Z3X0R)
# ==============================================================================

set -euo pipefail

echo "=========================================================="
echo "🚀 ĐANG CẬP NHẬT MÁY CHỦ APEX DNS & MOCK SUITE (ANH TÚ VIP)"
echo "=========================================================="

# Validate private credentials before changing any service or installed source.
: "${ANHTU_CERTS_DIR:?Set ANHTU_CERTS_DIR to administrator-provisioned TLS credentials}"
if [[ ! "$ANHTU_CERTS_DIR" =~ ^/[A-Za-z0-9_./-]+$ ]]; then
    echo "ANHTU_CERTS_DIR must be an absolute path without spaces or control characters" >&2
    exit 1
fi
for name in server.crt server.key ca.crt ca.der; do
    if [ ! -s "$ANHTU_CERTS_DIR/$name" ]; then
        echo "Missing administrator-provisioned TLS file: $name" >&2
        exit 1
    fi
done
export ANHTU_CERTS_DIR
python3 - <<'PYTLS'
import hashlib, os, ssl
from pathlib import Path
certs = Path(os.environ["ANHTU_CERTS_DIR"])
context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
context.load_cert_chain(str(certs / "server.crt"), str(certs / "server.key"))
if ssl.PEM_cert_to_DER_cert((certs / "ca.crt").read_text()) != (certs / "ca.der").read_bytes():
    raise SystemExit("ca.crt and ca.der do not match")
if hashlib.sha256((certs / "ca.der").read_bytes()).hexdigest() == "3133647944b2bf47e42999559c53c3364209782fa38a31224beb8235e5d511df":
    raise SystemExit("Legacy public CA is compromised; provision a new private CA")
PYTLS
# Port ownership and firewall policy belong to the administrator.

# 3. Tải và đồng bộ mã nguồn mới nhất
BASE_URL="https://raw.githubusercontent.com/K4Z3X0R/NguyenNgocAnhTu/master/.github/scripts"
RAW_REPO="https://raw.githubusercontent.com/K4Z3X0R/NguyenNgocAnhTu/master"

DIRS=("/opt/anhtu-dns" "/root/apex_dns_suite")
FOUND_DIR=""

for D in "${DIRS[@]}"; do
    if [ -d "$D" ]; then
        FOUND_DIR="$D"
        echo "📂 Cập nhật thư mục hiện có: $D"
        mkdir -p "$D/certs"
        # Preserve administrator-provisioned TLS credentials during source updates.
        curl --fail --silent --show-error --location --proto =https -o "$D/server.py" "${BASE_URL}/server.py"
        curl --fail --silent --show-error --location --proto =https -o "$D/locket_full_firebase.json" "${BASE_URL}/locket_full_firebase.json"
        # Profiles are generated from the provisioned CA by the server.
        chown -R root:root "$D" 2>/dev/null || true
        chmod +x "$D/server.py" 2>/dev/null || true
    fi
done

if [ -z "$FOUND_DIR" ]; then
    DEFAULT_DIR="/opt/anhtu-dns"
    echo "📂 Tạo thư mục cài đặt mới: $DEFAULT_DIR"
    mkdir -p "$DEFAULT_DIR/certs"
    curl --fail --silent --show-error --location --proto =https -o "$DEFAULT_DIR/server.py" "${BASE_URL}/server.py"
    curl --fail --silent --show-error --location --proto =https -o "$DEFAULT_DIR/locket_full_firebase.json" "${BASE_URL}/locket_full_firebase.json"
    # Profiles are generated from the provisioned CA by the server.
    chmod +x "$DEFAULT_DIR/server.py" 2>/dev/null || true
    FOUND_DIR="$DEFAULT_DIR"
fi

# 4. Tự động khởi tạo systemd service nếu chưa có
SERVICE_FILE="/etc/systemd/system/anhtu-dns.service"
if [ ! -f "$SERVICE_FILE" ] && [ -d "/etc/systemd/system" ]; then
    echo "⚙️ Thiết lập anhtu-dns.service tự khởi chạy cùng hệ điều hành..."
    cat << EOF > "$SERVICE_FILE"
[Unit]
Description=Anh Tu VIP Apex DNS & Mock Suite
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=$FOUND_DIR
Environment="ANHTU_CERTS_DIR=$ANHTU_CERTS_DIR"
ExecStart=/usr/bin/python3 $FOUND_DIR/server.py
Restart=always
RestartSec=3
LimitNOFILE=65535

[Install]
WantedBy=multi-user.target
EOF
    systemctl daemon-reload
    systemctl enable anhtu-dns
    echo "  ✓ Đã kích hoạt anhtu-dns.service"
fi

# 5. Khởi động lại dịch vụ DNS
echo "🔄 Khởi động lại dịch vụ DNS..."
for unit in anhtu-dns apex-dns; do
    if systemctl list-unit-files "$unit.service" --no-legend | grep -Fq "$unit.service"; then
        mkdir -p "/etc/systemd/system/$unit.service.d"
        printf '[Service]\nEnvironment="ANHTU_CERTS_DIR=%s"\n' "$ANHTU_CERTS_DIR" > "/etc/systemd/system/$unit.service.d/20-private-tls.conf"
    fi
done
if systemctl list-units --full -all | grep -Fq "anhtu-dns.service"; then
    systemctl daemon-reload
    systemctl restart anhtu-dns
    echo "  ✓ Đã restart anhtu-dns.service"
fi

if systemctl list-units --full -all | grep -Fq "apex-dns.service"; then
    systemctl daemon-reload
    systemctl restart apex-dns
    echo "  ✓ Đã restart apex-dns.service"
fi

# Verify a real DNS wire response over TLS before reporting success.
python3 - <<'PYDNS'
import os, ssl, struct, urllib.request
from pathlib import Path
host = os.environ.get("SERVER_IP", "13.229.210.222") + ".sslip.io"
query = struct.pack("!6H", 0xA17E, 0x0100, 1, 0, 0, 0) + b"\x07example\x03com\x00\x00\x01\x00\x01"
request = urllib.request.Request("https://" + host + "/dns-query", data=query,
    headers={"Content-Type": "application/dns-message"})
context = ssl.create_default_context(cafile=str(Path(os.environ["ANHTU_CERTS_DIR"]) / "ca.crt"))
with urllib.request.urlopen(request, context=context, timeout=10) as response:
    wire = response.read(65536)
    if response.status != 200 or response.headers.get_content_type() != "application/dns-message":
        raise SystemExit("DoH health check failed: unexpected HTTP response")
    if len(wire) < 12 or wire[:2] != query[:2] or not wire[2] & 0x80 or wire[3] & 0x0F:
        raise SystemExit("DoH health check failed: invalid or unsuccessful DNS response")
print("Source update and TLS-verified DoH health check completed.")
PYDNS
