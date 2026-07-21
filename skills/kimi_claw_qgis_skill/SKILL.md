---
name: kimi-claw-qgis-skill
description: QGIS FTTH network preparation, validation, and automation. Use when the user asks about QGIS workflows, snapping, merging layers, topology validation, layer management, GeoPackage creation, FTTH network design, cable sizing, splitter ratios, BOQ generation, or any PyQGIS scripting task. Covers layer naming conventions, CRS checks, snapping workflows, topology checker rules, attribute validation, geometry checks, and plugin preparation (Labeler, Splicing Plan, BOM).
---

# Claw QGIS Skill — FTTH Network Preparation & Validation

For Mustafa M M Ellaham — Standard Workflow
Last updated: 2026-07-08

## Skill References

- **FTTH domain knowledge & patterns**: See [references/ftth_patterns.md](references/ftth_patterns.md) for splitter ratios, cable sizing, naming conventions, BOQ materials, snap rules, styling standards, and common workflows.
- **PyQGIS API reference**: See [references/qgis_api_reference.md](references/qgis_api_reference.md) for complete PyQGIS API knowledge base and code generation patterns.
- **Skill metadata & architecture**: See [references/root.md](references/root.md) for skill overview, dynamic code generation approach, and file purposes.
- **Executable scripts**: See [scripts/call.py](scripts/call.py) for the entry point — reasoning, code generation, and execution handler.

---

## 1. STANDARD LAYER NAMES (Never Rename These)

### Input Layers for Labeling Plugin
| Layer Name | Geometry | Required Columns |
|------------|----------|-----------------|
| `Aggregation_polygons` | Polygon | `ID` (integer) |
| `Block_polygons` | Polygon | `ID` (integer), `name` (text), `ag_parent` (text) |
| `Feeder_aggregation` | Point | (no mandatory columns) |
| `Distributions joints` | Point | (no mandatory columns) |
| `Distribution` | Line | (no mandatory columns) |
| `core_cable` | Line | `ID` (integer), `size` (integer), `type` (text: CC0x/FC/LC) |
| `New Gum poles` OR `customized_poles` | Point | (no mandatory columns) |
| `Premise data` | Point | All house info columns |

### Reference Layers (Manual Operations)
| Layer Name | Geometry | Purpose |
|------------|----------|---------|
| `Distributions joints` polygon (user-created) | Polygon | DJ service areas — create one polygon per DJ, column `Block` (text) required |
| `Drops` | Line | Drop cables from DJ to house |
| `Erven` | Polygon | Property boundaries |
| `Feeder` | Line | Raw feeder lines before merge |
| `Link_Aggregation` | Polygon | Link aggregation areas |
| `links` | Line | Link cables |
| `non_connectable` | Point | Non-connectable premises |
| `overview_polygon` | Polygon | Project overview boundary |

### Critical Rule
`core_cable` layer MUST have columns `size` (integer: 12/24/48/72/96/144/288) and `type` (text: CC0x/FC/LC) filled for every row.

---

## 2. CRS (Coordinate Reference System)

All layers MUST use the same CRS before any operation.
- Project CRS: check at bottom-right of QGIS window
- Layer CRS: right-click layer → Properties → Source → Geometry and Coordinate Reference System
- If mismatch: right-click layer → Export → Save Features As → select correct EPSG

---

## 3. SNAP WORKFLOW (Do in This Exact Order)

### Step 1 — Snap `Distributions joints` (DJ) to Poles
```
Processing Toolbox → Snap geometries to layer
Input layer: Distributions joints
Reference layer: New Gum poles (or customized_poles)
Tolerance: 5 meters
Behavior: Prefer closest point, insert extra vertices where required
Run
```
**Validation**: Check no DJ is more than 5m from nearest pole.

### Step 2 — Snap `Drops` to `Distributions joints`
```
Processing Toolbox → Snap geometries to layer
Input layer: Drops
Reference layer: Distributions joints
Tolerance: 5 meters
Behavior: Prefer closest point, insert extra vertices where required
Run
```
**Validation**: Every drop cable must start or end at a DJ point.

### Step 3 — Snap `Premise data` to `Drops`
```
Processing Toolbox → Snap geometries to layer
Input layer: Premise data
Reference layer: Drops
Tolerance: 5 meters
Behavior: Prefer closest point, insert extra vertices where required
Run
```
**Validation**: Every house point must be within 5m of a drop cable endpoint.

### Step 4 — Snap `Distribution` (DC) to `Feeder_aggregation` (FJ)
```
Processing Toolbox → Snap geometries to layer
Input layer: Distribution
Reference layer: Feeder_aggregation
Tolerance: 5 meters
Behavior: Prefer closest point, insert extra vertices where required
Run
```
**Validation**: Every DC line must connect to an FJ point.

### Step 5 — Snap `Distribution` (DC) to `Distributions joints` (DJ)
```
Processing Toolbox → Snap geometries to layer
Input layer: Distribution
Reference layer: Distributions joints
Tolerance: 5 meters
Behavior: Prefer closest point, insert extra vertices where required
Run
```
**Validation**: Every DC line must connect to a DJ point at the other end.

---

## 4. TOPOLOGY VALIDATION (QGIS Topology Checker Plugin)

### Open Topology Checker
```
Plugins → Topology Checker → Topology Checker Panel
```

### Rule 1: FJ Points Must Be Inside AG Polygons
```
Add Rule:
  Layer: Feeder_aggregation
  Rule: Point must be covered by polygon
  Against: Aggregation_polygons
Run
```
**Fix errors**: Move FJ points inside their AG polygons. 1 FJ per AG — relationship is always 1-to-1.

### Rule 2: DJ Points Must Be Inside Block Polygons
```
Add Rule:
  Layer: Distributions joints
  Rule: Point must be covered by polygon
  Against: Block_polygons
Run
```
**Fix errors**: Move DJ points inside their Block polygons.

### Rule 3: DJ Points Must Be Inside DJ Polygons
```
Add Rule:
  Layer: Distributions joints
  Rule: Point must be covered by polygon
  Against: Distributions joints (polygon layer)
Run
```
**Fix errors**: Adjust DJ polygons to cover their DJ points.

### Rule 4: Premise Data Must Be Inside DJ Polygons
```
Add Rule:
  Layer: Premise data
  Rule: Point must be covered by polygon
  Against: Distributions joints (polygon layer)
Run
```
**Fix errors**: Adjust DJ polygons to cover all houses in their area.

### Rule 5: Distribution Lines Must Not Have Dangles
```
Add Rule:
  Layer: Distribution
  Rule: Line must not have dangles
  Against: (none)
Run
```
**Fix errors**: Extend dangling lines to connect to FJ or DJ points. Every DC line must have both ends connected.

### Rule 6: Drops Must Not Have Dangles
```
Add Rule:
  Layer: Drops
  Rule: Line must not have dangles
  Against: (none)
Run
```
**Fix errors**: Extend dangling drop cables to connect to DJ or house.

### Rule 7: core_cable Must Not Have Dangles
```
Add Rule:
  Layer: core_cable
  Rule: Line must not have dangles
  Against: (none)
Run
```
**Fix errors**: Ensure core cables are continuous with no loose ends.

### Rule 8: DJ Polygons Must Not Overlap
```
Add Rule:
  Layer: Distributions joints (polygon layer)
  Rule: Polygon must not overlap
  Against: (none)
Run
```
**Fix errors**: Redraw polygon boundaries so they don't cross.

### Rule 9: Block_polygons Must Not Overlap
```
Add Rule:
  Layer: Block_polygons
  Rule: Polygon must not overlap
  Against: (none)
Run
```
**Fix errors**: Redraw block boundaries so they don't cross.

### Rule 10: Distribution Lines Must Not Self-Intersect
```
Add Rule:
  Layer: Distribution
  Rule: Line must not self-intersect
  Against: (none)
Run
```
**Fix errors**: Redraw crossing DC lines to have a proper node at intersection.

---

## 5. ATTRIBUTE TABLE CHECKS

### Check core_cable Columns
```
Right-click core_cable → Open Attribute Table
Verify:
  - Column `size` exists and has values (12, 24, 48, 72, 96, 144, or 288)
  - Column `type` exists and has values (CC0x, FC, or LC)
  - No NULL or empty cells in these columns
  - No duplicate ID values
```

### Check Block_polygons Columns
```
Right-click Block_polygons → Open Attribute Table
Verify:
  - Column `ag_parent` exists and matches AG names (AG01, AG02, etc.)
  - Column `name` exists for each block
  - No NULL values in ID column
```

### Check DJ Polygon Block Column
```
Right-click Distributions joints (polygon layer) → Open Attribute Table
Verify:
  - Column `Block` exists with valid block names
  - Every row has a Block value
```

### Check for Duplicate IDs
```
For each of: Aggregation_polygons, Block_polygons, core_cable:
  Open Attribute Table
  Click ID column header to sort
  Visually scan for duplicate numbers
  OR use Field Calculator to flag duplicates:
    Expression: array_count(array_agg("ID", "ID"), "ID") > 1
```

---

## 6. GEOMETRY VALIDATION

### Check Validity of All Layers
```
Processing Toolbox → Check validity
Input layer: [each layer one by one]
Method: QGIS
Run
```
**Fix errors**: Invalid geometries cause plugin crashes. Repair or redraw invalid features.

### Check for NULL Geometries
```
Processing Toolbox → Extract by expression
Expression: $geometry IS NULL
Run on each layer
```
**If any results**: Delete rows with NULL geometries — they cause crashes.

---

## 7. DJ POLYGON CREATION (If Missing)

### Create DJ Polygons from Scratch
```
1. Layer → Create Layer → New GeoPackage Layer
   Name: dj_polygons
   Geometry: Polygon
   CRS: match project CRS
   Add field: Block (String, 50)

2. Toggle editing ON

3. For each DJ:
   Add Polygon Feature → Draw polygon around DJ and its houses
   Enter Block name (must match Block_polygons name)
   Save

4. Repeat for all DJs — one polygon per DJ
```

### Alternative: Buffer + Dissolve by Block
```
Processing Toolbox → Buffer
  Input: Distributions joints
  Distance: 50 meters
  Dissolve result: NO
Run

Then manually adjust each buffer to proper boundaries.
```

---

## 8. FIND RELATIONS (Join Attributes)

### Which Block Contains Each DJ?
```
Processing Toolbox → Join attributes by location (summary)
Base layer: Distributions joints
Join layer: Block_polygons
Predicate: Intersects
Fields to add: name, ID
Run
```

### Which DJ Polygon Contains Each House?
```
Processing Toolbox → Join attributes by location (summary)
Base layer: Premise data
Join layer: Distributions joints (polygon layer)
Predicate: Within
Fields to add: Block
Run
```

### Which AG Contains Each FJ?
```
Processing Toolbox → Join attributes by location (summary)
Base layer: Feeder_aggregation
Join layer: Aggregation_polygons
Predicate: Within
Fields to add: ID
Run
```

### Count Houses Per DJ
```
Processing Toolbox → Count points in polygon
Polygons: Distributions joints (polygon layer)
Points: Premise data
Count field name: house_count
Run
```

### Count DJs Per Block
```
Processing Toolbox → Count points in polygon
Polygons: Block_polygons
Points: Distributions joints
Count field name: dj_count
Run
```

---

## 9. FORMATTING OPERATIONS

### Rename Field
```
Processing Toolbox → Refactor fields
Input layer: [layer]
Click field → Edit → change name
Run
```

### Add New Field
```
Open Attribute Table → Toggle Editing ON → Open Field Calculator
  Create new field: YES
  Output field name: [name]
  Output field type: [Integer/String/Real]
  Expression: [value or formula]
  OK → Save Edits
```

### Calculate Field from Another Field
```
Field Calculator → Expression examples:
  "old_field"  (copy value)
  concat('AG', format_number("ID", 2))  (format as AG01, AG02)
  "size" || 'F'  (concatenate, e.g., 144 + F = 144F)
```

### Delete Features by Selection
```
Select features using expression or by clicking
Toggle Editing ON
Delete selected features (Delete key or trash icon)
Save edits
```

### Export Layer to New File
```
Right-click layer → Export → Save Features As
Format: ESRI Shapefile or GeoPackage
File name: [path]
CRS: select from list or use current
Run
```

---

## 10. COMMON SELECT BY EXPRESSION QUERIES

### Find Unsnapped DJs (distance > 5m from nearest pole)
```
Layer: Distributions joints
Select by expression:
  distance($geometry, aggregate('New Gum poles', 'min', $geometry, intersects(buffer($geometry, 5)))) > 5
```

### Find Houses Not Inside Any DJ Polygon
```
Layer: Premise data
Select by expression:
  overlay_within('Distributions joints') = false
```

### Find DC Lines Without FJ Connection
```
Layer: Distribution
Select by expression:
  NOT overlay_intersects('Feeder_aggregation')
```

### Find Empty Block Column in DJ Polygons
```
Layer: Distributions joints (polygon layer)
Select by expression:
  "Block" IS NULL OR "Block" = ''
```

### Find core_cable Rows With Missing Size or Type
```
Layer: core_cable
Select by expression:
  "size" IS NULL OR "type" IS NULL OR "type" = ''
```

### Find Duplicate IDs
```
Layer: any layer with ID column
Select by expression:
  array_count(array_agg("ID", "ID"), "ID") > 1
```

---

## 11. COMPLETE WORKFLOW CHECKLIST

### Phase 1: Data Preparation
- [ ] All layers loaded with correct CRS
- [ ] `core_cable` has `size` and `type` columns filled
- [ ] `Block_polygons` has `name` and `ag_parent` columns
- [ ] DJ polygons exist with `Block` column
- [ ] No layers are in edit mode

### Phase 2: Snapping (5 steps)
- [ ] Snap `Distributions joints` → `New Gum poles` / `customized_poles` (5m)
- [ ] Snap `Drops` → `Distributions joints` (5m)
- [ ] Snap `Premise data` → `Drops` (5m)
- [ ] Snap `Distribution` → `Feeder_aggregation` (5m)
- [ ] Snap `Distribution` → `Distributions joints` (5m)

### Phase 3: Topology Validation
- [ ] Rule 1: `Feeder_aggregation` inside `Aggregation_polygons`
- [ ] Rule 2: `Distributions joints` inside `Block_polygons`
- [ ] Rule 3: `Distributions joints` inside DJ polygons
- [ ] Rule 4: `Premise data` inside DJ polygons
- [ ] Rule 5: `Distribution` no dangles
- [ ] Rule 6: `Drops` no dangles
- [ ] Rule 7: `core_cable` no dangles
- [ ] Rule 8: DJ polygons no overlap
- [ ] Rule 9: `Block_polygons` no overlap
- [ ] Rule 10: `Distribution` no self-intersect
- [ ] All errors fixed — 0 errors remaining

### Phase 4: Attribute Checks
- [ ] Check validity on all layers (no invalid geometries)
- [ ] Check for NULL geometries on all layers
- [ ] Verify `core_cable` size/type columns complete
- [ ] Verify `Block_polygons` ag_parent column complete
- [ ] Verify DJ polygon `Block` column complete
- [ ] Check for duplicate IDs

### Phase 5: Run Labeling Plugin
- [ ] Select all layers in plugin dialog
- [ ] Match field names (ID columns)
- [ ] Set PARAM_BUFFER = 5 (matches snap tolerance)
- [ ] Set PARAM_AREA and PARAM_ZONE
- [ ] Set PARAM_OVERWRITE as needed
- [ ] Run plugin
- [ ] Verify output in attribute tables

### Phase 6: Run Splicing Plan Plugin
- [ ] Verify project is labeled
- [ ] Select layers in splicing plan dialog
- [ ] Browse for output Excel path
- [ ] Run plugin
- [ ] Verify Excel output

### Phase 7: Run BOM Plugin
- [ ] Select layers in BOM dialog
- [ ] Choose cable size
- [ ] Browse for splicing plan CSV (optional)
- [ ] Set pole type
- [ ] Run plugin
- [ ] Verify BOM Excel (5 sheets)

---

## 12. CRITICAL RULES (Always Enforce)

1. **1 FJ per AG** — relationship is always 1-to-1. FJ must be physically inside its AG polygon.
2. **Snap first, validate second, label third** — never skip snapping or validation.
3. **PARAM_BUFFER = snap tolerance** — both must be the same value (default 5m).
4. **core_cable size and type columns must be filled** — plugin reads from these, not from a parameter.
5. **FC numbering is per-type** — CC0x (literal), then FC01/FC02/FC03, then LC01/LC02/LC03. Counter resets per type group.
6. **DJ numbering follows Block ID** — not FJ order or geometric distance.
7. **Pole direction is FJ→DJ** — independent of line drawing direction. Uses node projection.
8. **Slack = 8%** of route length for FC cables.
9. **DC fixed length = measured + 10m, round up** to nearest {50,80,100,120,150,180,200,250,300,350}.
10. **Close QGIS and restart fresh** after any crash before installing a new plugin version.
11. **Delete old validation report** before re-running the Labeler after fixes.
12. **Use exact layer names** — never rename `Aggregation_polygons`, `Block_polygons`, `Feeder_aggregation`, `Distributions joints`, `Distribution`, `core_cable`, `New Gum poles`/`customized_poles`, `Premise data`.

---

*This skill guide contains all QGIS commands, processes, and validation rules for FTTH network preparation. No plugin-specific labeling data is included — this is for data preparation and validation only.*
*Last updated: 2026-07-08*
