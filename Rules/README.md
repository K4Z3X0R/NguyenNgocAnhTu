# 🛡️ Rule-Sets Directory (v3.2.6-apex)

Bộ quy tắc định tuyến, bảo mật & chặn quảng cáo chuẩn hóa cho **Shadowrocket, Surge, Loon, LanceX, Stash, Egern & Quantumult X** (kiểm định tự động bằng `sinkhole_safety.py` & `validate.py`, 0 xung đột chéo):

- `Ads.list`: Chặn quảng cáo rác, pop-up & mạng quảng cáo Việt Nam/Quốc tế (đồng bộ chuẩn sạch từ `bigdargon/hostsVN` Nov 2026).
- `Tracking.list`: Chặn theo dõi/telemetry mà **không** chặn nhầm Firebase (`firebaseinstallations`/`firebaseio`), Deep Link (`app.link`/`branch.io`) hay Push Notification.
- `Gambling.list`: Chặn trang cá độ, cờ bạc trực tuyến.
- `Banking_VN.list`: `DIRECT` 100% cho toàn bộ ngân hàng, ví điện tử & cổng thanh toán Việt Nam.
- `Direct.list`: `DIRECT` cho dịch vụ nội địa VN, Apple CDN, GitHub/GitLab (đảm bảo tải script/rule không bao giờ treo) & luồng đăng nhập.
- `Gaming_Direct.list`: `DIRECT` giảm ping cho Liên Quân, PUBG, Free Fire, Genshin, Valorant, Steam, Discord Voice...
- `AI_Proxy.list`: Danh sách tên miền AI (OpenAI, Claude/MCP, Gemini, Grok, Cursor...) cho người dùng có node VPN riêng.
- `Streaming_Proxy.list`: Danh sách streaming quốc tế (Netflix, Disney+, HBO Max, Hulu, Peacock, Paramount+, BBC iPlayer, DAZN, ABEMA, TVING, Wavve).
- `Proxy.list`: Danh sách dịch vụ quốc tế tùy chọn cho người dùng có node Proxy riêng.

Cập nhật: 2026-12-01 bởi Nguyễn Ngọc Anh Tú (@K4Z3X0R).
