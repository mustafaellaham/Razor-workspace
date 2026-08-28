# 📋 Project Index — Kimi Workspace

> **How to use this file:** Find your project below, then start a new Kimi chat and say the **Resume Phrase** exactly as written. I'll read the context from memory and pick up where we left off.

---

## 🚀 Quick Resume Guide

Kimi chats start fresh each time. To continue any project, open a **new chat** and paste the **Resume Phrase** from the project below. I auto-read `MEMORY.md` and daily logs, so I'll have full context within seconds.

---

## 🔥 Active Projects

### 1. FTTH Auto BOM Generator v3.0 (Makanye Zone 1)
| | |
|:---|:---|
| **Status** | 🟡 In Progress — Phase 2 (Wizard UI) |
| **Last Active** | 2026-08-17 |
| **Resume Phrase** | *"Continue the FTTH BOM project for Makanye Zone 1"* or *"Open BOM session"* |
| **QGIS Project** | `D:\all planning Huawei Vumatel drive\Makanye Zone 1\BOM\Makanye CRC35 BOM.qgz` |
| **GeoPackage** | `VTN_HHS_MKYZ1_(Makanye Zone 1)_REV.0.7.gpkg` |
| **GitHub** | [qgis-plugins/ftth_auto_bom](https://github.com/mustafaellaham/qgis-plugins) |

**What it is:** QGIS plugin that auto-generates Bill of Materials from FTTH network designs. Scans layers, classifies cables, configures manholes, and exports Excel BOMs.

**Current Status:**
- ✅ Phase 1 complete — Layer scanner + topology analyzer tested
- ✅ CRC checks all pass
- ✅ Cable quantities computed (splitters, joints, closures, poles)
- 🟡 **Blocked:** Need to confirm dead-end rules (user says 2 at turns, Vumatel spec says 1)
- 🟡 **Blocked:** Need to confirm 3-way hook rules (per-pole vs at-turns-only)
- ⬜ Phase 2 — Build wizard UI (3-step QWizard)
- ⬜ Phase 3 — Cable lengths, dead-end/tangent counts from geometry

**Key Files:**
- [DESIGN.md](DESIGN.md) — Full v3.0 architecture design
- [bom_wizard_v4.py](bom_wizard_v4.py) — Latest wizard prototype
- [BOM_Makanye_Zone1.csv](BOM_Makanye_Zone1.csv) — Generated BOM output
- [BOM_QUANTITY_AUDIT.md](BOM_QUANTITY_AUDIT.md) — Audit log

**Pending Decisions:**
1. Dead-end rule: 1 or 2 at direction changes?
2. 3-way hook rule: per-pole-per-cable or at-turns-only?
3. Cable OD selections for 9 cables (Step 2 of wizard)
4. Joint types per manhole (MGR_MH01, CAG02)

---

### 2. QGIS "All Zones S35" Master Project
| | |
|:---|:---|
| **Status** | 🟢 Maintenance / Active Use |
| **Last Active** | 2026-08-02 |
| **Resume Phrase** | *"Open the all zones s35 QGIS project"* or *"Work on the merged Distribution layers"* |
| **Project Path** | `C:\VUMATEL drive\all sites QGIS\all zones CRC35\New all zones s35\New all zones s35\all zones s35.qgz` |
| **CRS** | EPSG:32735 |

**What it is:** Master QGIS project containing 8 FTTH zones. Used for planning, analysis, and layer merging.

**Zones Included:**
| Zone Code | Full Name | Status |
|-----------|-----------|--------|
| MGR_Z01 | Megoring | Active |
| GMH_Z01 | Ga-Motholo | Active |
| MGR_Z02 | MGR Zone 2 | Active |
| MKK_Z01 | Makeketela | Active |
| BDM_Z01 | Badimong | Active |
| MKY_Z1 | Makanye Zone 1 | Active |
| GMG_Z1 | Ga-Magowa Zone 1 | Active |
| GMG_Z02 | Ga-Magowa Zone 2 | Active |

**Key Files Created:**
- `all_Distribution_merged.gpkg` — 3,076 features (merged 9 Distribution layers)
- `all_Distribution_joints_merged.gpkg` — 2,863 features (merged 8 DJ layers)

**Last Tasks:**
- Merged all Distribution layers across zones
- Merged all Distribution Joint layers
- Counted poles near DC cables (7,006 of 7,572 poles within 5m)
- Distribution joint type counts: 757×1:8, 2,076×1:9, 30×M8/M16

---

## 🔌 QGIS Plugins Collection

All plugins live in: `C:\VUMATEL drive\automation tools\github\`  
GitHub repo: [github.com/mustafaellaham/qgis-plugins](https://github.com/mustafaellaham/qgis-plugins)

| Plugin | Status | Description | Resume Phrase |
|--------|--------|-------------|---------------|
| **ftth_auto_bom** | 🟡 In Dev | Auto-generates BOM from QGIS FTTH layers | *"Continue the FTTH BOM plugin"* |
| **ftth_labeler_v8.6.19** | 🟢 Active | Label management for FTTH networks | *"Work on the FTTH labeler plugin"* |
| **precon_cable_optimizer** | 🟢 Active | Drop cable length optimization | *"Continue the precon cable optimizer"* |
| **kimi_qgis_bridge_v5_1_ADVANCED** | 🟢 Active | Bridge between Kimi AI and QGIS | *"Work on the Kimi QGIS bridge"* |
| **kmz_converter** | 🟢 Active | KMZ file conversion utilities | *"Work on the KMZ converter"* |
| **claw_monitor** | 🟢 Active | Monitoring utilities | *"Work on claw monitor"* |

---

## ✅ Completed Projects

### GitHub Workspace Setup
| | |
|:---|:---|
| **Status** | ✅ Complete |
| **Date** | 2026-07-13 |
| **Resume Phrase** | *"Update my GitHub repos"* or *"Push changes to GitHub"* |

**Repos Configured:**
- **Razor-workspace:** [github.com/mustafaellaham/Razor-workspace](https://github.com/mustafaellaham/Razor-workspace) — This workspace files
- **qgis-plugins:** [github.com/mustafaellaham/qgis-plugins](https://github.com/mustafaellaham/qgis-plugins) — QGIS plugin collection

**Git Config:**
- User: `Mlaham` / `mustafaellaham@gmail.com`
- Path: `C:\Program Files\Git\`
- Workflow: `git add -A` → `git commit -m "msg"` → `git push`

---

### System Optimization (Razer Blade 16)
| | |
|:---|:---|
| **Status** | ✅ Complete |
| **Date** | 2026-07-05 |
| **Resume Phrase** | *"Check my laptop performance"* or *"Run system maintenance"* |

**What was done:**
- Power plan → High Performance (Auto)
- WiFi driver updated: 22.180.0.4 → 24.50.0.4
- Bluetooth driver updated → 24.40.10.3
- Intel UHD Graphics → 32.0.101.7088
- Removed 7 Razer bloat startup entries
- System Restore Point created

**System Specs:**
- Razer Blade 16 (RZ09-0483)
- i9-13950HX | 32GB DDR5-5600 | RTX 4070 8GB | 1TB NVMe
- Windows 11 Home 25H2 (Build 26200)

---

### Multi-Monitor Setup (PowerToys FancyZones)
| | |
|:---|:---|
| **Status** | ✅ Complete |
| **Date** | 2026-07-23 |
| **Resume Phrase** | *"Fix my multi-monitor setup"* or *"Configure FancyZones"* |

**Setup:**
- Laptop: 3840×2400 @ 120Hz (RTX 4070)
- External: 1920×1080 @ 60Hz (Intel UHD)
- PowerToys FancyZones configured with Shift-drag snapping

---

## 📝 Utility Scripts & Tools

| Script | Purpose | Location |
|--------|---------|----------|
| `analyze_counts.py` | Analyze feature counts in QGIS layers | Workspace root |
| `analyze_wayleave.py` | Wayleave analysis | Workspace root |
| `crc_check.py` | BOM CRC validation | Workspace root |
| `create_erven.py` | Erven grid generation | Workspace root |
| `zone_counter_qgis.py` | Zone feature counter | `scripts/` |
| `label_audit_qgis.py` | Label quality audit | `scripts/` |
| `mcp_client.py` | MCP client | `scripts/` |

---

## 🧠 Memory Files (Session Logs)

Daily conversation logs are stored in: `C:\Users\qsp\.kimi_openclaw\workspace\memory\`

| Date | Key Topics |
|------|-----------|
| [2026-08-17](memory/2026-08-17.md) | BOM v4 wizard, system maintenance |
| [2026-08-02](memory/2026-08-02.md) | BOM quantities, CRS fix to EPSG:32735 |
| [2026-07-24](memory/2026-07-24.md) | GPU discussion, auto-save preference set |
| [2026-07-23](memory/2026-07-23.md) | Multi-monitor, Kaspersky, QGIS label QA |
| [2026-07-18](memory/2026-07-18.md) | BOM build items prep (session limit hit) |
| [2026-07-13](memory/2026-07-13.md) | GitHub setup, repo creation |
| [2026-07-07](memory/2026-07-07.md) | All zones merged layers, zone renaming |
| [2026-07-05](memory/2026-07-05.md) | System optimization, driver updates |

---

## 🎯 How to Resume Any Project

1. **Open a new Kimi chat** (chats don't resume — each is fresh)
2. **Say the Resume Phrase** from the project table above
3. **I will auto-load:**
   - `SOUL.md` — who I am
   - `USER.md` — your preferences
   - `MEMORY.md` — long-term project memory
   - `memory/YYYY-MM-DD.md` — recent session logs
4. **Within 10 seconds**, I'll have full context and we continue

**Pro tip:** You can also say *"Check PROJECTS.md"* and I'll read this file to remind you what's available.

---

*Last updated: 2026-08-28*
