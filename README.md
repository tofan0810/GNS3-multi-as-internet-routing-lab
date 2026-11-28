# Đồ án Internet Routing (GNS3) — Định tuyến liên miền BGP, OSPF, RIPv2 & Static Routing

> **English:** [Read the English version here](README.en.md)

Mô hình mô phỏng định tuyến Internet đa hệ thống tự trị (Multi-AS) hoàn chỉnh trên **GNS3** sử dụng **8 router Cisco c2691 (IOS 12.4)**. Đồ án kết nối 3 Autonomous Systems (`AS 64652`, `AS 64752`, `AS 64852`) và 1 mạng khách hàng (`D1`) kết nối dự phòng 2 ISP, bao gồm định tuyến nội miền/liên miền, điều hướng lưu lượng BGP, kiểm thử hội tụ khi đứt link, giám sát chủ động IP SLA, xác thực MD5 và phân tích gói tin bằng Wireshark.

---

## Sơ đồ mạng & Kiến trúc

Hệ thống gồm **8 router** và **4 phân mạng LAN** (`LAN-A`, `LAN-B`, `LAN-C`, `LAN-D` mô phỏng qua cổng `Loopback1` `/26`):

| Vùng / AS | Router | Định tuyến nội bộ (IGP / Static) | Kết nối ngoài / Peering |
| :--- | :--- | :--- | :--- |
| **AS 64652** (Khách hàng / Edge AS A) | `A1`, `A2`, `A3` | **RIPv2** (`passive-interface` ở cổng biên, `default-information originate`) | eBGP với `B1` (`L4`), eBGP với `C1` (`L5`), iBGP (`A2 ↔ A3`) |
| **AS 64752** (ISP B) | `B1`, `B2`, `B3` | **OSPF Area 0** (`point-to-point` trên `Loopback1` để giữ nguyên mask `/26`) | eBGP với `A2` (`L4`) & `C1` (`L9`), iBGP full-mesh (`B1, B2, B3`) |
| **AS 64852** (ISP C) | `C1` | Kết nối trực tiếp + Static Route về `D1` | eBGP với `A3` (`L5`) & `B3` (`L9`) |
| **Khách hàng D** | `D1` | **Static & Floating Static Route** (Đường chính qua `C1`, dự phòng qua `B2` với `AD = 200`) | Dual-homed tới `C1` (`L10`) và `B2` (`L11`) |

---

## Các nội dung & kỹ thuật đã triển khai

1. **Quy hoạch địa chỉ IP & Phần cứng**
   - Cấu hình `Loopback0` (`/32` làm Router-ID), `Loopback1` (`/26` cho 4 mạng LAN) và các liên kết `/30` point-to-point trên cả 8 router Cisco `c2691` (gắn card `NM-1FE-TX` ở slot 1).
2. **Định tuyến nội miền (IGP & Static)**
   - **Static & Floating Static Routing** trên `D1` (`AD = 1` qua `C1`, `AD = 200` dự phòng qua `B2`) cùng route trả về trên `C1` và `B2`.
   - **RIPv2** trong `AS 64652` với `no auto-summary`, `passive-interface FastEthernet1/0` và `default-information originate`.
   - **OSPF Area 0** trong `AS 64752` dùng wildcard mask chính xác (`0.0.0.0`) và `ip ospf network point-to-point` trên `Loopback1`.
3. **Định tuyến liên miền (BGP)**
   - **eBGP** qua các đường dây `/30` nối trực tiếp (`A2–B1`, `A3–C1`, `B3–C1`).
   - **iBGP** qua `Loopback0` kết hợp `update-source Loopback0` và `next-hop-self` trên các router biên.
   - Chỉ quảng bá đúng 4 dải mạng LAN `/26` (`LAN-A`, `LAN-B`, `LAN-C`, `LAN-D`).
4. **Chính sách định tuyến BGP & Chống làm Transit**
   - **Điều hướng Outbound:** Đặt `Local Preference = 200` trên `A2` (`FROM_ISPB_IN`) để ưu tiên đi ra qua `ISP B`.
   - **Điều hướng Inbound:** Dùng `AS-Path Prepending` (`64652 64652 64652`) trên `A3` (`TO_ISPC_OUT`) để lưu lượng từ ngoài vào `LAN-A` ưu tiên đi qua `ISP B`.
   - **Chống Transit (Non-Transit):** Áp `ip prefix-list ONLY_LANA` theo chiều `out` trên `A2` và `A3` để ngăn `AS 64652` trở thành cầu trung chuyển giữa `ISP B` và `ISP C`.
5. **Kiểm thử sự cố & Thời gian hội tụ**
   - Đo và đối chiếu cơ chế phát hiện lỗi của **Static** (rớt Lớp 1), **RIPv2** (`180s` Invalid / `240s` Flush), **OSPF** (`40s` Dead Interval) và **BGP** (`180s` Hold Time khi tắt 1 đầu vs. `bgp fast-external-fallover` khi rớt cả 2 đầu).
6. **Nhiệm vụ nâng cao**
   - **N1 — Giám sát chủ động (`IP SLA + Track`):** Cấu hình `ip sla 1` (ICMP Echo mỗi `5s`) và `track 1 rtr 1 reachability` trên `D1` để tự động chuyển sang đường dự phòng `B2` khi đầu xa `C1` gặp sự cố.
   - **N2 — Xác thực định tuyến MD5:** Bật xác thực MD5 đồng bộ cho **RIPv2** (key-chain), **OSPF** (`area 0 authentication message-digest`) và **eBGP** (`neighbor ... password`).
   - **N6 — Phân tích gói tin bằng Wireshark:** Bắt và phân tích gói tin thô **BGP** (`OPEN`, `UPDATE`, `KEEPALIVE`) và **RIPv2** (`UDP 520`, Multicast `224.0.0.9`, mã băm MD5).

---

## Cấu trúc thư mục

```text
.
├── configs/                                  # File cấu hình đầy đủ của 8 router (A1..D1)
├── IRL-7252/                                 # Project GNS3 & file topology (IRL-7252.gns3)
├── report/
│   ├── Bao-cao-IRL-7252.pdf                  # Báo cáo đồ án hoàn chỉnh (PDF)
│   ├── topology_full.png                     # Sơ đồ topology toàn mạng
│   └── images/                               # Ảnh chụp nghiệm thu & kết quả đo hội tụ
├── check_gns3_status.py                      # Script hỗ trợ kiểm tra trạng thái node/project GNS3
├── Bắt & Soi BGP trên Link L4.pcapng         # File bắt gói tin Wireshark: phiên BGP trên Link L4 (A2 <-> B1)
└── Bắt & Soi RIPv2 trên Link L1.pcapng       # File bắt gói tin Wireshark: bản tin RIPv2 trên Link L1 (A1 <-> A2)
```

---

## Yêu cầu môi trường

- **GNS3** (đã kiểm thử với IOS Cisco `c2691` 12.4 + module `NM-1FE-TX`)
- **Wireshark** (tùy chọn, dùng để mở xem các file `.pcapng`)
- **Python 3** (tùy chọn, dùng để chạy `check_gns3_status.py`)

---

## Hướng dẫn chạy nhanh

1. Mở file `IRL-7252/IRL-7252.gns3` bằng **GNS3**.
2. Đảm bảo GNS3 trên máy đã nạp đúng IOS image Cisco `c2691`.
3. Khởi động cả 8 router và kiểm tra thông mạng giữa `LAN-A`, `LAN-B`, `LAN-C`, `LAN-D` bằng lệnh `ping <IP-LAN-đích> source Loopback1`.
4. Xem chi tiết cấu hình từng router tại `configs/` hoặc toàn bộ quy trình kiểm thử và nghiệm thu trong `report/Bao-cao-IRL-7252.pdf`.
