# Internet Routing Lab (GNS3) — Multi-AS BGP, OSPF, RIPv2 & Static Routing

> **Tiếng Việt:** [Xem bản tiếng Việt tại đây](README.md)

A complete multi-AS Internet routing simulation built in **GNS3** using **8 Cisco c2691 (IOS 12.4)** routers. This lab models an interconnected network across three Autonomous Systems (`AS 64652`, `AS 64752`, `AS 64852`) and a dual-homed customer network (`D1`), covering IGP/EGP routing, BGP traffic engineering, failover convergence testing, active IP SLA monitoring, MD5 routing authentication, and Wireshark packet analysis.

---

## Network Topology & Architecture

The topology consists of **8 routers** and **4 LAN segments** (`LAN-A`, `LAN-B`, `LAN-C`, `LAN-D` simulated via `Loopback1` `/26` interfaces):

| Region / AS | Routers | Internal Routing | External / Peering |
| :--- | :--- | :--- | :--- |
| **AS 64652** (Customer / Edge AS A) | `A1`, `A2`, `A3` | **RIPv2** (`passive-interface` on edge, `default-information originate`) | eBGP to `B1` (`L4`), eBGP to `C1` (`L5`), iBGP (`A2 ↔ A3`) |
| **AS 64752** (ISP B) | `B1`, `B2`, `B3` | **OSPF Area 0** (`point-to-point` on `Loopback1` to preserve `/26`) | eBGP to `A2` (`L4`) & `C1` (`L9`), iBGP full-mesh (`B1, B2, B3`) |
| **AS 64852** (ISP C) | `C1` | Directly connected + Static to `D1` | eBGP to `A3` (`L5`) & `B3` (`L9`) |
| **Customer D** | `D1` | **Static & Floating Static Route** (Primary via `C1`, Backup via `B2` with `AD = 200`) | Dual-homed to `C1` (`L10`) and `B2` (`L11`) |

---

## Implemented Features & Lab Modules

1. **Base Addressing & Hardware Setup**
   - Configured `Loopback0` (`/32` Router-IDs), `Loopback1` (`/26` LAN subnets), and `/30` point-to-point links across all 8 Cisco `c2691` routers (`NM-1FE-TX` module in slot 1).
2. **Intra-Domain Routing (IGP & Static)**
   - **Static & Floating Static Routing** on `D1` (`AD = 1` primary via `C1`, `AD = 200` backup via `B2`) with return static routes on `C1` and `B2`.
   - **RIPv2** in `AS 64652` with `no auto-summary`, `passive-interface FastEthernet1/0`, and `default-information originate`.
   - **OSPF Area 0** in `AS 64752` using exact `/32` wildcard masks (`0.0.0.0`) and `ip ospf network point-to-point` on `Loopback1`.
3. **Inter-Domain Routing (BGP)**
   - **eBGP** peering over directly connected `/30` links (`A2–B1`, `A3–C1`, `B3–C1`).
   - **iBGP** peering over `Loopback0` with `update-source Loopback0` and `next-hop-self` on border routers.
   - Advertised only the four `/26` LAN prefixes (`LAN-A`, `LAN-B`, `LAN-C`, `LAN-D`).
4. **BGP Routing Policy & Non-Transit Enforcement**
   - **Outbound Traffic Engineering:** `Local Preference = 200` on `A2` (`FROM_ISPB_IN`) to prefer `ISP B` over `ISP C`.
   - **Inbound Traffic Engineering:** `AS-Path Prepending` (`64652 64652 64652`) on `A3` (`TO_ISPC_OUT`) so external ASes prefer `ISP B` to reach `LAN-A`.
   - **Non-Transit Filtering:** `ip prefix-list ONLY_LANA` applied outbound on `A2` and `A3` to prevent `AS 64652` from acting as a transit AS between `ISP B` and `ISP C`.
5. **Failure & Convergence Testing**
   - Measured failover behavior across **Static** (Layer 1 drop), **RIPv2** (`180s` Invalid / `240s` Flush), **OSPF** (`40s` Dead Interval), and **BGP** (`180s` Hold Time vs. immediate `bgp fast-external-fallover`).
6. **Advanced Tasks**
   - **N1 — Active Failover Monitoring (`IP SLA + Track`):** Configured `ip sla 1` (ICMP Echo every `5s`) and `track 1 rtr 1 reachability` on `D1` to detect remote-end failures on `L10` and trigger automatic failover to `B2`.
   - **N2 — MD5 Routing Authentication:** Enabled MD5 authentication across **RIPv2** (key-chain), **OSPF** (`area 0 authentication message-digest`), and **eBGP** (`neighbor ... password`).
   - **N6 — Wireshark Packet Analysis:** Captured and analyzed raw **BGP** (`OPEN`, `UPDATE`, `KEEPALIVE`) and **RIPv2** (`UDP 520`, Multicast `224.0.0.9`, MD5 digest) frames.

---

## Repository Structure

```text
.
├── configs/                                  # Running configurations for all 8 routers (A1..D1)
├── IRL-7252/                                 # GNS3 project workspace & topology file (IRL-7252.gns3)
├── report/
│   ├── Bao-cao-IRL-7252.pdf                  # Final lab report (PDF)
│   ├── topology_full.png                     # Full network topology diagram
│   └── images/                               # Verification & failover test screenshots
├── check_gns3_status.py                      # Helper script to inspect GNS3 node/project status
├── Bắt & Soi BGP trên Link L4.pcapng         # Wireshark capture: BGP session on Link L4 (A2 <-> B1)
└── Bắt & Soi RIPv2 trên Link L1.pcapng       # Wireshark capture: RIPv2 updates on Link L1 (A1 <-> A2)
```

---

## Requirements

- **GNS3** (tested with Cisco `c2691` IOS 12.4 image + `NM-1FE-TX` slot module)
- **Wireshark** (optional, for inspecting `.pcapng` packet captures)
- **Python 3** (optional, for running `check_gns3_status.py`)

---

## Quick Start

1. Open `IRL-7252/IRL-7252.gns3` in **GNS3**.
2. Ensure your GNS3 appliance has the Cisco `c2691` IOS image mapped.
3. Start all 8 routers and verify end-to-end reachability between `LAN-A`, `LAN-B`, `LAN-C`, and `LAN-D` using `ping <target-LAN-IP> source Loopback1`.
4. Refer to `configs/` for the complete per-router configurations or `report/Bao-cao-IRL-7252.pdf` for the full lab report and verification results.
