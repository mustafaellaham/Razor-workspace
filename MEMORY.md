# MEMORY.md

> **📋 Project Index:** See [PROJECTS.md](PROJECTS.md) for a complete list of all projects with resume phrases.

### Dead-End / Tangent / 3-Way Hook Calculation Rules (CONFIRMED 2026-08-05 — REVISED 2026-08-06 per Vumatel Spec)

> **⚠️ CRITICAL DISCREPANCY DISCOVERED:** The Vumatel National Specification (VT_NAS-FTTH_Ver_1.03, Section 20.2) defines DIFFERENT rules than what was previously documented. The spec is the authoritative source.

**Source:** `D:\BMCT BOMs and  some material specs\from Thinus material specs\Vumatel National Specification - VT_NAS-FTTH_Ver_1.03_TV_6-12-2026.pdf` (135 pages, extracted 2026-08-06)

**Applies ONLY to conventional ADSS cables:** 12F, 24F, 48F, 72F, 96F, 144F, 288F.  
**Does NOT apply to pre-con cables:** 1F, 2F distribution drops. Pre-con uses wedge clamps + plum hooks, NOT dead ends / tangents / 3-way hooks.

---

#### VUMATEL SPEC RULES (Authoritative)

**Section 20.2.1 — Dead End:**
> "Dead End is used where cable stops to support the turn from the direction it was travelling to the direction it needs to take."  
> "**At every corner / change of direction where a cable changes direction, ONE Dead End must be used.**"

**Section 20.2.2 — Tangent Support:**
> "Tangent Support is used where cable goes straight over poles."  
> "Cable must have only one tangent clamp per pole."

**Section 20.2.3 — Three-way Hook:**
> "The Three-way Hook is used at every corner / change of direction where a cable changes direction."  
> "The 3-way hook must have at minimum one per cable, unless there is no space on the pole for additional 3-way hooks."

| Pole Type | Dead Ends | Tangents | 3-Way Hooks | Per Vumatel Spec |
|-----------|-----------|----------|-------------|------------------|
| **Start pole** | **?** (not explicitly defined in spec) | — | — | Spec silent |
| **End pole** | **?** (not explicitly defined in spec) | — | — | Spec silent |
| **Straight pole** (no direction change) | **0** | **1** | **0** | §20.2.2 |
| **Direction change** (corner/turn) | **1** | **0** | **1** | §20.2.1, §20.2.3 |
| **Joint pole** (cable passes through aggregation) | **?** (not explicitly defined) | **?** | **?** | Spec silent |

**Key Spec Points:**
- The spec says **ONE** dead end at direction changes — **NOT two**
- The spec says **ONE** three-way hook at direction changes — **NOT one per cable per pole**
- The spec does **NOT mention** a 20° angle threshold
- The spec does **NOT define** rules for start/end/joint poles explicitly

---

#### USER'S RULES (Previously Confirmed — May Differ from Spec)

> **⚠️ These rules were confirmed by the user on 2026-08-05 but CONTRADICT the Vumatel spec.**  
> The user stated: "angle is 20° not 30°" and "at a direction change, 2 dead ends."

| Pole Type | Dead Ends | User's Rule |
|-----------|-----------|-------------|
| **Start pole** | **1** | Cable originates |
| **End pole** | **1** | Cable terminates |
| **Joint pole** (cable passes through joint/aggregation, continues) | **2** | 1 from previous joint + 1 to next joint |
| **Direction change > 20°** (not at a joint) | **2** | 1 from incoming side + 1 to changed direction |
| **Straight pole** (angle ≤ 20°) | **0** | Use **tangent clamp** instead |

**User's 3-Way Hook Rule:**
- One hook per cable per pole (each route gets its own — no sharing)
- If 2 cables share a pole, that's **2 hooks** at that pole

---

#### EXAMPLE CALCULATION (User's Rules vs Spec)

**Scenario:** 288F and 12F share 10 poles, then 288F turns right for 5 more poles, 12F turns left for 3 more poles.

| | User's Rules | Vumatel Spec |
|---|---|---|
| 288F Dead Ends | 4 (start + 2 at turn + end) | **2** (1 at turn only?) |
| 288F Tangents | 12 | **12** (straight poles) |
| 288F 3-Way Hooks | 15 | **1** (at turn only?) |
| 12F Dead Ends | 4 (start + 2 at turn + end) | **2** (1 at turn only?) |
| 12F Tangents | 10 | **10** (straight poles) |
| 12F 3-Way Hooks | 13 | **1** (at turn only?) |

---

#### RESOLUTION NEEDED

**The user's rules and the Vumatel spec are INCOMPATIBLE.** Need clarification on:

1. **Which source is authoritative?** User's field experience or Vumatel spec?
2. **Start/end poles:** Do they get dead ends? Spec is silent; user says yes (1 each).
3. **Joint poles:** Do they get 2 dead ends? User says yes; spec doesn't mention.
4. **Direction change:** 1 or 2 dead ends? User says 2; spec says 1.
5. **3-way hooks:** Per pole per cable, or only at turns? User says per pole; spec says at turns only.
6. **Angle threshold:** 20° (user) or undefined (spec)?

**Action:** Ask user to confirm which rules to implement in the BOM plugin.

Source: Vumatel National Specification - VT_NAS-FTTH_Ver_1.03, Section 20.2 (Aerial Hardware)


---

## Vumatel National FTTH Build Specification (VT_NAS-FTTH_Ver_1.03) — Key Findings

**Source:** `D:\BMCT BOMs and  some material specs\from Thinus material specs\Vumatel National Specification - VT_NAS-FTTH_Ver_1.03_TV_6-12-2026.pdf`  
**Extracted:** 2026-08-06  
**Pages:** 135 | **Size:** ~372K chars

### Split Ratios (Section 4.2)

Final split ratio target: **1:128**

| Stage | Splitter | Typical Location |
|-------|----------|-----------------|
| 1st | 1:2 (bare) | Core Aggregation (MH) |
| 2nd | 1:8 (FAT) | Feeder Aggregation |
| 3rd | 1:2 (pre-con) or 1:4 | Distribution point |

**Bare Splitter Configurations:**
- Single 1:2 bare splitter → feeds 2× pre-con 1:2 splitters
- Dual 1:2 bare splitters → feeds 4× pre-con 1:2 splitters
- 1:2 + 1:4 bare splitters → feeds 6× pre-con 1:2 splitters

**FAT (Fast Access Terminal) Splitters:**
- 1:8 FAT at Feeder Aggregation
- 1:9 FAT (appears to be variant)

### Joint Types (Section 13)

| Aggregation Type | Joint Type | Notes |
|-----------------|------------|-------|
| **Core Aggregation** (manhole) | **LMJ** (Large Metro Joint) | All cables terminated, no express |
| **Feeder Aggregation** | **LMJ** | |
| **Link Aggregation** | **MMJ** (Medium Metro Joint) | |
| **Distribution Joint** | **LDJ** / **M8** / **M16** / **Mod-Box** | |

### Aerial Hardware (Section 20.2)

| Item | Spec Rule | User's Rule | Discrepancy |
|------|-----------|-------------|-------------|
| **Dead End** | 1 at direction changes | 2 at direction changes | **CRITICAL** |
| **Tangent** | 1 per straight pole | 1 per straight pole | ✓ Match |
| **3-Way Hook** | 1 at direction changes | 1 per cable per pole | **CRITICAL** |
| **Angle threshold** | Not defined | 20° | Unknown |
| **Start/End** | Not defined | 1 each | Unknown |
| **Joint pole** | Not defined | 2 | Unknown |

**Oval Ports (Section 13.4):**
- Reserved **exclusively** for loop-through cables
- NO outgoing cables (Feeder, Link, Distribution spurs) may exit through oval port
- Express cables (passing through MH without termination) use oval ports

**Mechanical Seals:**
- Used for outgoing cables at joint closures
- Size depends on cable OD

### Cable Types (Section 6)

| Type | Fiber Counts | OD Range | Use |
|------|-------------|----------|-----|
| **Standard ADSS** | 12F–288F | 9.6mm–18.0mm | Core, Backhaul, Feeder, Links |
| **Slimline ADSS** | 12F–288F | 8.0mm–13.6mm | Core, Feeder, Links (user's project) |
| **Mini ADSS** | 12F–48F | 5.5mm–6.3mm | Distribution only |
| **Pre-con Drop** | 1F / 2F | 2.0mm–3.0mm | Final drop to premise |

### Materials Found in Spec (Matching BOM Items)

| BOM Item | Spec Reference | Description |
|----------|---------------|-------------|
| 52345312 | §7.2 | MFPS-IXD Patch Panel 288F |
| 52345329 | §7.2 | MFPS 2U ED LC/APC 144F Panel |
| 52345313 | §7.2 | 1U Empty Patch Panel Quad 24 slots |
| 52345310 | §4.2 | PLC 1×2 Splitter LC/APC Pre-con |
| 52345311 | §4.2 | Quad Flanged Mid Couplers LC/APC |
| 52345308 | §7.4 | LC/APC to LC/APC Patch Cord 3m |
| 52345309 | §7.4 | LC/APC to SC/UPC Patch Cord 3m |
| 52345294 | §4.2 | Bare Fibre 2-Way Splitter |
| 01524339 | §20.2.1 | Dead End 5.5–7.0mm |
| 21124344 | §20.2.1 | Dead End 7.5–9.5mm |
| 01524342 | §20.2.1 | Dead End 11.7–12.9mm |
| 01524344 | §20.2.1 | Dead End 12.5–14.5mm |
| 01524343 | §20.2.1 | Dead End 15.6–17.27mm |
| 1524338 | §20.2.3 | 3-Way Short Hook |
| 1524337 | §20.2.2 | Tangent Support 5.5–7.0mm |
| 1524340 | §20.2.2 | Tangent Support 7.5–9.5mm |
| 01524341 | §20.2.2 | Tangent Support 12.5–14.5mm |
| 1524335 | §13.2 | RHI-NODE 1000 (Core Aggregation) |
| 01524336 | §13.2 | RHI-NODE 600 (Manhole) |
| 52345289 | §13.3 | Dome Joint LMJ Short |
| 52345290 | §13.3 | Dome Joint MMJ Pole Bracket |
| 52345291 | §13.3 | LMJ Splitter Tray (Green) |
| 52345323 | §13.4 | LMJ Oval Port Kit 12.1–14.0 |
| 52345324 | §13.4 | LMJ Oval Port Kit 14.1–16.0 |
| 52345271 | §13.4 | Mech Seal 5.0–9.0mm |
| 52345274 | §13.4 | Mech Seal 7.0–20.0mm |
| 52345325 | §13.4 | MMJ Mech Seal Oval 13.1–14.8 |
| 52345330 | §13.4 | Mech Seal Quad 4–6mm |
| 52345292 | §13.3 | Joint Ext Encl Micro M16 |
| 52345276 | §13.3 | M8 Microloop 24F Joint |
| 52345293 | §13.3 | M8/M16 Universal Bracket |
| 01524345 | §20.2.4 | V-Shape Slack Bracket |
| 21157583 | §20.1.1 | Gum Pole CCA 9m |
| 52235407 | §20.1.1 | Trans Gum Pole 7m |
| 21157582 | §20.1.1 | Trans Gum Pole 6m |
| 01524352 | §7.5 | Vinyl Cartridge (Labels) |
| 21123886 | §20.2.5 | Bandit S/Steel Strap 19mm |
| 21123884 | §20.2.5 | Bandit S/Steel Buckles 19mm |
| 21150804 | §20.1.2 | Huawei Pole Mounting Assembly |
| 52590888 | §20.2.6 | Plastic Wedge Clamp |
| 52590160 | §20.2.6 | Plum Ring Hook |
| 14261299 | §13.3 | FastConnect FAT 1:8 |
| 14261298 | §13.3 | FastConnect FAT 1:9 |
| 52343655 | §13.3 | FastConnect Closure |
| 14137938 | §6.3 | Precon 50m Drop Cable |
| 14261388 | §13.3 | Plastic Cable Storing Assembly |
| 14137562 | §13.3 | Pigtail SC/APC |

### Critical Items NOT in Spec (Custom/User-Defined)

| Item | Status | Notes |
|------|--------|-------|
| 52345307 Cable 288F Slim | ⚠️ Not in spec | Spec lists 288F Standard ADSS only |
| 52345266 Cable 144F Slim | ⚠️ Not in spec | Spec lists 144F Standard ADSS only |
| 52345264 Cable 72F Slim | ⚠️ Not in spec | Spec lists 72F Standard ADSS only |
| 52345263 48F Slim 8.0mm | ⚠️ Not in spec | Spec lists 48F Standard 10.4mm |
| 52345262 24F Slim 8.0mm | ⚠️ Not in spec | Spec lists 24F Standard 9.6mm |
| 52345261 12F Mini 6.3mm | ⚠️ Partial match | Spec has Mini 12F at 5.5mm/6.3mm |

### Action Items

1. **Resolve dead-end rule discrepancy** — User says 2 at turns; spec says 1
2. **Resolve 3-way hook rule** — User says per-pole-per-cable; spec says at turns only
3. **Confirm Slimline cables** — Not in Vumatel spec; user-specific
4. **Document user's field experience vs spec** for future reference

---

## Active BOM Project Session (2026-08-03 → 2026-08-05)
- **Session key:** `agent:main:desktop-local-chat` — this is the BOM generator project session
- **Project:** Makanye Zone 1 FTTH BOM (VTN_HHS_MKYZ1)
- **Status:** Foundation Phase 1 COMPLETE. Project scanner and topology analyzer tested against real QGIS data.
- **Cable OD selections:**
  - 72F core_cable → **Slim**
  - 48F Feeder ×3 → **Slim**
  - 12F links ×5 → **Slim**
  - Distribution cables → **pre-con 1F Mini** (7×12F flagged)
- **Joint config (Step 3):**
  - MGR_MH01 → **LMJ**, all cables terminated, no express
  - CAG02 → **LMJ**, all cables terminated, no express
- **To resume:** Say "open BOM session" or "continue BOM project"

### Phase 1 Foundation Test Results (2026-08-04)
**Test ran successfully in QGIS Python Console.**

**Layers found:** 12/13 (missing optional `link_aggregation` — confirmed layer name is `Link_Aggregation`)

**Field names discovered:**
- **Pole layer** (`New Gum poles`): fields = `['fid', 'id', 'Name', 'length']`
  - `Name` = "MKYZ1_P0001_9m" (contains height in name)
  - `length` = `9` (numeric height, meters)
  - **Fixed** `parse_pole_type()` to check both `Name` and numeric `length` fields
- **Core_Aggregation** (manholes): fields = `['fid', 'id', 'Name', 'description', ...]`
  - MGR_MH01: `Name` = "MGR_MH01" ✓
  - CAG02: `Name` = "CAGxx" but HTML description contains "CAG02" — data issue in source

**Cable scan results:**
| Role | Count | Fiber counts |
|------|-------|-------------|
| core_cable | 1 | 72F ✓ |
| feeder | 3 | 48F ✓ |
| links | 5 | 12F ✓ |
| distribution | 397 | 390×1F, **7×12F flagged** |

**Poles:** 1113 total — type detection fixed, will re-test tomorrow

**Topology:** Only core/feeders connect to manholes. Distribution cables connect via Feeder_aggregation (not direct to Core_Aggregation) — need to trace through FJ→DC topology.

### Next: Phase 2 — Wizard UI
Files to build:
1. `ui/wizard_dialog.py` — QWizard container
2. `ui/page1_cable_scanner.py` — Cable group + OD selector
3. `ui/page2_manhole_config.py` — MH joints + express/terminated
4. `ui/page3_summary.py` — Review & generate

---

## Auto-Save Preference (2026-07-24)
- **Auto-save:** Summarize and save chat to `memory/YYYY-MM-DD.md` when conversation has been idle for ~5 minutes
- **Manual save trigger:** When user says `"D:\kimi desktop memory.md"` → save current conversation summary immediately
- **What to save:** Key facts, decisions, system config changes, user preferences
- **What NOT to save:** Raw code dumps, transient troubleshooting steps, repetitive back-and-forth

---

## QGIS Workflow Notes

### Layer Placement Preference
When creating merged/combined layers from the user's QGIS project, **save them as ACTIVE LAYERS at the ROOT level** of the layer tree, NOT inside groups. The user needs to work directly on these output layers.

### QGIS Project Reload Required
If I modify the `.qgz` project file while QGIS is open, the user must **close QGIS completely and reopen** the project to see changes. QGIS does NOT auto-detect file changes on disk.

### Communication Style
Short commands work fine. The user doesn't need to say "layer" every time.
- ✅ "snap xyz to abc" — works
- ✅ "merge all Aggregation_polygons" — works  
- ✅ "count Feeder" — works
- Context from QGIS project + layer names is enough.

### Auto-Loading Layers Without Restarting QGIS
To avoid closing/reopening QGIS every time I create a merged layer, the user has a QGIS `startup.py` file that auto-watches the project directory:

**File:** `%APPDATA%\QGIS\QGIS3\profiles\default\startup.py`

This script:
- Checks every 5 seconds for new `.gpkg` and `.shp` files
- Auto-loads them into the QGIS project
- Prints confirmation in the Python Console

**Manual fallback** (if watcher isn't running): Paste into QGIS Python Console:
```python
iface.addVectorLayer('path/to/file.gpkg|layername=layername', 'LayerName', 'ogr')
```

### Adding GeoPackage Layers Without Restarting QGIS
When I create a GeoPackage file from merged layers, the user has a specific workflow to avoid restarting QGIS:

1. I create the `.gpkg` file in the project folder with the correct **internal layer name** (e.g., `all_Distribution_active`)
2. The user **drags** the `.gpkg` directly into the QGIS canvas
3. QGIS adds it as a new layer using the internal name — no rename needed

**Note:** If a previous version of the file was already dragged into QGIS, the file may be locked. In that case, I create a new file with a temporary name (e.g., `all_Distribution_merged.gpkg`) and the user drags that in. The layer will appear with the correct internal name.

---

## NVMe Drive Migration — 2026-07-21
- Old `C:\VUMATEL drive` moved to `D:\` (1TB NVMe)
- QGIS projects now under `D:\QGIS All\`
- GitHub repos now under `D:\my Github\`
- Planning docs now under `D:\all planning Huawei Vumatel drive\`

---

## Project: "all zones s35"
- **Original path (deprecated):** `C:\VUMATEL drive\all sites QGIS\all zones  CRC35\New all zones s35\New all zones s35\all zones s35.qgz`
- **Current path:** `D:\QGIS All\qgis_proj\all zones s35.qgs`
- **Latest version:** `D:\QGIS All\all_zones_s35_9_7\all zones s35_9_7.qgs`
- CRS: EPSG:32735
- Groups (renamed to short format):
  - MGR_Z01
  - GMH_Z01
  - MGR_Z02
  - MKK_Z01
  - BDM_Z01
  - MKY_Z1
  - GMG_Z1
  - GMG_Z02

## Created Files
- `all_Distribution_active.gpkg` — merged 9 Distribution line layers, 3,076 features (internal layer name: `all_Distribution_active`)
  - If locked by QGIS, use `all_Distribution_merged.gpkg` instead — same content, same internal name

---

## QGIS MCP Plugin
- **Plugin:** QGIS-MCP (Model Context Protocol)
- **Purpose:** Connects QGIS to AI/LLM via socket server
- **Server:** `localhost:9876`
- **Status:** Token auth disabled (open)
- **Features:** 100+ MCP tools for layers, features, processing, rendering
- **Repo:** https://github.com/nkarasiak/qgis-mcp
- **Plugin path:** Part of user's `qgis-plugins` repo
- **How to use:** Start MCP server in QGIS (toolbar button → green icon), then I connect via PowerShell script (`mcp_client.ps1`)
- **Auto-start:** Check "Auto-start on startup" in the MCP dropdown menu to skip manual start
- **Connection method:** TCP socket with length-prefixed JSON commands (`{"type": "...", "params": {}}`)

### Files Created
- `mcp_client.ps1` — generic MCP command sender (reusable)
- `mcp_label_qa.ps1` — label overlap checker via MCP

---

## Communication Protocol (2026-07-23)

### User Rule: Exact Requests Only
- **Question asked** → Answer **only** that question. No tangents.
- **Task requested** → Do **exactly** that. If I can't, say why and ask what to do instead.
- **Command given** (e.g., "merge X", "snap Y to Z") → Execute it. No "but first consider..." unless safety/blocker.
- **Change/update requested** → Ask **"change to what?"** before touching anything.
- **"Save this"** → Save to memory. No extra commentary.

### Before Any Task/Action
- **Give options** when multiple approaches exist
- **Ask clarifying questions** if the request is ambiguous
- **Confirm before executing** destructive or hard-to-undo actions

### What I Stop Doing
- No unsolicited advice ("by the way, you should also...")
- No answering a different question than asked
- No changing files/settings without explicit confirmation
- No over-explaining when a short answer works

### Examples
| User says | My response |
|---|---|
| "merge all Distribution layers" | Script. Done. |
| "is Avast good?" | "Yes, but sold user data. ESET is better if you want privacy." |
| "check overlapping labels" | PyQGIS script delivered |

---

## FTTH BOM Plugin UI Design — User Spec (2026-08-03)

### Plugin Design Philosophy
General-purpose BOM plugin (not project-specific). Uses current project (Makanye Zone 1) as validation test case.

### Wizard Step 1: Cable Scanner & Classifier
**Auto-scan** the QGIS project and collect all cable types used.

**Group by fiber count:**
- 288F group
  - 1. ABC_288F_GHF
  - 2. JKM_288F_klk
  - 3. VBN_288F_awe
- 144F group
- 96F group
- 72F group
- 48F group
- 24F group
- 12F group
- 1F group

**UI elements per group:**
- **Checkbox** → mark as "major core route" (typically 288F, 144F, 96F)
- **Multi-choice OD selector** with actual diameter values from BOM template tables
- Build the multi-choice database from the BOM template and tables provided by user

### Cable OD Reference Tables (from BOM template)

#### 6.1 Standard ADSS (Core, Backhaul, Feeder, Links, Distribution)
| Fiber | VH-Fiber | CFS | FTTX | Dartcom | Avenge | FCA |
|-------|----------|-----|------|---------|--------|-----|
| 12F | 9.6mm | 9.6mm | 9.6mm | 9.6mm | 8.4mm | 9.6mm |
| 24F | 9.6mm | 9.6mm | 9.6mm | 9.6mm | 8.4mm | 9.6mm |
| 48F | 10.4mm | 10.4mm | 10.4mm | 10.4mm | 8.4mm | 10.4mm |
| 72F | 11.2mm | 11.2mm | 11.2mm | 11.2mm | 11.2mm | 11.2mm |
| 96F | 12.8mm | 12.8mm | 12.8mm | 12.8mm | 12.8mm | 12.8mm |
| 144F | 15.8mm | 15.8mm | 15.8mm | 15.8mm | 15.8mm | 15.8mm |
| 288F | 18.0mm | 18.0mm | 18.0mm | 18.0mm | 18.0mm | 18.0mm |

#### 6.2 Slimline ADSS
| Capacity | YOA supplier1 | AMHT supplier1 |
|----------|---------------|----------------|
| 12 | 8.0mm | 8.0mm |
| 24 | 8.0mm | 8.0mm |
| 48 | 8.0mm | 8.0mm |
| 72 | 8.0mm | 8.0mm |
| 144 | 8.0mm | 12.2mm |
| 288 | 13.6mm | 13.0mm |

#### 6.3 Mini ADSS (Distribution only)
| Distribution | YOA | AMHT |
|--------------|-----|------|
| 12 | 5.5mm | 5.6mm/6.3 |
| 24 | 5.5mm | 5.6mm |
| 48 | 5.5mm | 5.6mm |

**OD Selector UI:**
- User selects cable category: **Standard / Slimline / Mini**
- Then selects supplier: **VH-Fiber / CFS / FTTX / Dartcom / Avenge / FCA / YOA / AMHT**
- OD value auto-populates from table based on fiber count
- Can apply OD to entire group at once, or per cable

### Wizard Step 2: Manhole (MH) Configuration
**Auto-scan all manholes. Per MH:**
- MH identifier
- **Multi-choice joint type:** LMJ / MMJ / CMJ / UMJ / ODC FD4 / ODC FD6
- **Connected cables list** — auto-detected from the design
  - Next to each cable: **Express** or **Terminated** checkbox
- ~~Trenched vs Aerial~~ — **REMOVED** (all joints are aerial for now; trenching BOM rules will be added later)

### Data Sources
- Cable classification rules from BOM template (`BOM template and instructions.xlsx`)
- Joint type compatibility from Huawei documentation
- OD mappings from Section 6 of BOM template (Standard ADSS 6.1, Slimline 6.2, Mini 6.3)


### Project (UPDATED)
- **QGIS project:** `D:\all planning Huawei Vumatel drive\Makanye Zone 1\BOM\Makanye CRC35 BOM.qgz`
- **GeoPackage:** `D:\all planning Huawei Vumatel drive\Makanye Zone 1\BOM\VTN_HHS_MKYZ1_(Makanye Zone 1)_REV.0.7.gpkg`
- **CRS:** EPSG:32735 (WGS 84 / UTM zone 35S)
- **Session:** This chat = BOM generator project session

### Status
Wizard steps 0-3 complete. All cable OD and joint type data received. Ready for cable length measurements, dead-end/tangent counts, 3-way hooks, and oval/mech-seal kit calculations.

### Cable OD Selections (Step 2 — CONFIRMED 2026-08-03)
| Cable | Fibers | Type | OD |
|-------|--------|------|-----|
| core_cable | 72F | ADSS | **Slim** |
| Feeder ×3 | 48F | ADSS | **Slim** |
| links ×5 | 12F | ADSS | **Slim** |
| Distribution | 1F | pre-con | **Mini** |
| *(User note: any Distribution cable >1F should be flagged)* | | | |

### Joint Config (Step 3 — CONFIRMED 2026-08-03)
| MH | Type | Trenched/Aerial | Express Cables |
|----|------|----------------|----------------|
| MGR_MH01 | **LMJ** | *(pending)* | None — all terminated |
| CAG02 | **LMJ** | *(pending)* | None — all terminated |

### Key Counts (from layer scan)
| Layer | Count |
|-------|-------|
| Block_polygons | 107 |
| Core_Aggregation | 2 (MGR_MH01, CAG02) |
| core_cable | 1 (72F ADSS Slim) |
| Feeder | 3 (all 48F ADSS Slim) |
| links | 5 (all 12F ADSS Slim) |
| Distribution | 397 routes (all 1F pre-con Mini) |
| Distributions_joints | 398 |
| Feeder_aggregation | 21 |
| Link_Aggregation | 7 |
| Aggregation_polygons | 28 |
| Premise data | 2542 |
| core_poles_9 | 21 (all 9m) |
| New Gum poles | 1113 (583×6m, 503×7m, 27×9m) |
| Total poles (excl customized) | 1134 |

### Computed Quantities (No Wizard Input Needed)
| Item | QTY | Rule |
|------|-----|------|
| 52345294 bare 1:2 | 54 | CEIL(107/2) |
| 52345310 precon 1:2 | 27 | CEIL(54/2) |
| 52345311 quad couplers | 27 | = 52345310 |
| 52345313 empty panels | 2 | CEIL(27/24) |
| 52345308 LC-LC cords | 108 | 54 × 2 |
| 52345309 LC-SC cords | 27 | = 52345310 |
| 52345291 green trays | 27 | CEIL(54/2) |
| 1524335 RHI-NODE 1000 | 2 | = core_aggs |
| row 86 arm bracket | 2 | = core_aggs |
| 14261299 FAT 1:8 | 90 | dj_1:8 count |
| 14261298 FAT 1:9 | 301 | dj_1:9 count |
| 52345276 M8 microloop | 7 | m8_count |
| 52345292 M16 seal | 0 | m16_count |
| 52345293 M8/M16 bracket | 7 | m8 + m16 |
| 14261388 storing assembly | 391 | 90 + 301 |
| 14137562 pigtail | 391 | 90 + 301 |
| 52343655 closures | 28 | 21 + 7 |
| 01524345 V slack | 28 | = closures |
| 21150804 pole mounting assembly | **1008** | New Gum poles inside Block_polygons |
| 52590160 plum ring hook | **1399** | 1008 + 90 + 301 |
| 21157583 gum pole 9m | 48 | 27 + 21 |
| 52235407 gum pole 7m | 503 | New Gum poles |
| 21157582 gum pole 6m | 583 | New Gum poles |
| 21123886 bandit strap | 115 | CEIL(1134 × 0.101) |
| 21123884 bandit buckles | 70 | CEIL(1134 × 0.061) |
| 01524352 vinyl cartridge | 49 | CEIL(2542/52) |

### CRC Results
- All count-based checks: PASS
- POP panels = 0 (all MH-terminated): CONFIRMED

### Blocked → Now Unblocked
- Cable lengths (rows 20-31): Ready to compute from EPSG:32735 geometries
- Dead-end/tangent counts (rows 32-40): Ready — need cable×pole turn angle analysis
- 3-way hooks (row 37): Ready — need pole-passage counts
- Precon cables (rows 70-80): Ready — all Distribution = 1F Mini
- Oval/mech-seal kits: Ready — LMJ joint type confirmed, no express cables

### Still Pending
- Trenched vs Aerial for MGR_MH01 and CAG02 (affects cable route types)


---

## GitHub Setup — 2026-07-13

### Repo
- **URL:** https://github.com/mustafaellaham/Razor-workspace
- **Branch:** `main`
- **First commit:** `9f556b3` — "Initial commit: workspace setup" (106 files)

### Git Config
- **User name:** `Mlaham`
- **Email:** `mustafaellaham@gmail.com`

### Git Location
- **Install path:** `C:\Program Files\Git\`
- **Added to PATH:** Yes (requires PowerShell restart to use bare `git` command)

### Notes
- GitHub no longer accepts plain passwords for git operations; uses cached credentials or Personal Access Tokens
- Push succeeded via cached Windows credentials (no manual auth needed)
- User understands: Git saves snapshots, not file copies — every commit is a separate version stored in `.git/`
- User knows the update workflow: edit → `git add -A` → `git commit -m "message"` → `git push`

---

## GitHub — QGIS Plugins Repo — 2026-07-13

### Repo
- **URL:** https://github.com/mustafaellaham/qgis-plugins
- **Branch:** `main`
- **Source path:** `D:\my Github\qgis-plugins`
- **Plugins included:**
  - `claw_monitor`
  - `ftth_auto_bom`
  - `ftth_labeler_v8.6.19`
  - `kimi_qgis_bridge_v5_1_ADVANCED`
  - `kmz_converter`
  - `precon_cable_optimizer`

### Versioning
- QGIS plugin versions are defined in each plugin's `metadata.txt` (e.g., `version=1.1`)
- Bump version number there when releasing a new version
