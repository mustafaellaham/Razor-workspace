# FTTH Domain Knowledge & Patterns
## Read this when generating code for FTTH network operations

---

## FTTH NETWORK HIERARCHY

```
Premise/ONT (Demand Point)
    ↑ Drop Cable (1-2 fibers)
    ↑ Distribution Joint (Splitter: 1:8, 1:16, 1:32)
    ↑ Distribution Cable (12-48 fibers)
    ↑ Distribution Joint (Splitter or splice)
    ↑ Feeder Cable (72-288 fibers)
    ↑ Feeder Joint / Splice Closure
    ↑ Central Office / OLT
```

## STANDARD SPLITTER RATIOS

| Demand Count | Splitter Ratio | Fiber Count |
|-------------|---------------|-------------|
| 1-2 | 1:2 | 2F |
| 3-4 | 1:4 | 4F |
| 5-8 | 1:8 | 8F |
| 9-16 | 1:16 | 16F |
| 17-32 | 1:32 | 32F |
| 33-64 | 1:64 | 64F |
| 65-128 | 1:128 | 128F |

Calculation: `ratio = 2 if count<=2 else 4 if count<=4 else 8 if count<=8 else 16 if count<=16 else 32 if count<=32 else 64 if count<=64 else 128`

## STANDARD FIBER COUNTS (Distribution Cable)

| Passings | Precon Cable Size |
|----------|------------------|
| 1-12 | 12F |
| 13-24 | 24F |
| 25-48 | 48F |
| 49-72 | 72F |
| 73-96 | 96F |
| 97-144 | 144F |
| 145-288 | 288F |

## CABLE NAMING CONVENTIONS

Typical cable name format: `VTN_HHS_MKYZ1_AG20_DC075.4_1F_ADSS_G.657.A1_(174m-184m)`
- `VTN` = Project code
- `HHS` = Area code
- `MKYZ1` = Zone
- `AG20` = Aerial/UG, Route ID
- `DC075.4` = Distribution Cable 075.4
- `1F` = From joint
- `ADSS` = Cable type
- `G.657.A1` = Fiber standard
- `(174m-184m)` = Start-end distance markers

## BOQ MATERIALS (Bill of Quantities)

### Per Pole
- 1 x Tangent Clamp (holds cable to pole, straight runs)
- 2 x Dead End (holds cable at direction changes)
- 1 x 3-Way Hook (for cable support)
- 1 x Pole Band (secures hardware to pole)

### Per Joint/Splice
- 1 x Dome Closure / Joint Closure
- 1 x Splice Tray
- Fiber splices count = number of fibers being spliced

### Per Drop Installation
- Drop cable length (measured)
- 1 x ONT (Optical Network Terminal)
- 1 x Wall Box / Faceplate
- 1 x Fiber Pigtail

## SNAP RULES

### Pole to Cable Snapping
- Tolerance: **1.0 meter** (pole must be within 1m of cable)
- Behavior: Prefer aligning nodes, insert extra vertices

### Premise to Drop Cable Snapping
- Tolerance: **10.0 meters** (premise within 10m of drop cable)
- Behavior: Prefer closest point

### Distribution Cable to Joint Snapping
- Tolerance: **5.0 meters**
- Behavior: End points snap to joint location

## FTTH STYLING STANDARDS

| Element | Color | Symbol | Size |
|---------|-------|--------|------|
| Coverage Zone | #90EE90 (green) | Fill | 35% opacity |
| Feeder Cable | #FF0000 (red) | Line 2.5px | — |
| Distribution Cable | #FFD700 (yellow) | Line 2px | — |
| Drop Cable | #2196F3 (blue) | Line 1px | — |
| Central Office | #FF0000 (red) | Square | 8px |
| Feeder Joint | #FF6600 (orange) | Circle | 6px |
| Distribution Joint | #FFD700 (yellow) | Triangle | 6px |
| Splitter | #FFEB3B (yellow) | Triangle | 6px |
| Pole | #8B4513 (brown) | Circle | 4px |
| Premise/Demand | #2196F3 (blue) | Circle | 3px |
| ONT Location | #00FF00 (green) | Circle | 3px |

## COMMON WORKFLOWS

### Workflow 1: Design Validation
1. Check all poles are snapped to cables (tolerance 1m)
2. Check all premises are snapped to drop cables (tolerance 10m)
3. Validate all cable geometries (no null, no invalid)
4. Check for duplicate cable names
5. Verify splitter ratios match demand counts

### Workflow 2: BOQ Generation
1. Count poles by type
2. Count joints (feeder + distribution)
3. Measure total cable lengths by type (feeder, distribution, drop)
4. Count splitters by ratio type
5. Calculate total fiber count needed

### Workflow 3: Path Trace
1. For each premise, find nearest drop cable
2. For each drop cable, find nearest distribution joint
3. For each distribution joint, find nearest feeder joint
4. Build complete path: Premise → Drop → Dist Joint → Feeder Joint → CO

### Workflow 4: Naming Convention Validation
1. Check all cables follow naming convention
2. Extract distance markers from names
3. Compare extracted distances with actual geometry length
4. Flag cables where difference > 10%

## TEXT PROCESSING PATTERNS

### Extract Distance from Cable Name
```python
import re
name = "VTN_HHS_MKYZ1_AG20_DC075.4_1F_ADSS_G.657.A1_(174m-184m)"
# Extract start and end distances
match = re.search(r'\((\d+)m-(\d+)m\)', name)
if match:
    start_dist = int(match.group(1))  # 174
    end_dist = int(match.group(2))    # 184
```

### Zero-Pad Numbers in Names
```python
# Convert '(174m-184m)' to '(0174m-0184m)'
new_name = re.sub(r'\((\d+)', lambda m: f"({m.group(1).zfill(4)}", name)
```

### Parse Cable Code
```python
parts = name.split('_')
project = parts[0]      # VTN
area = parts[1]         # HHS
zone = parts[2]         # MKYZ1
route = parts[3]        # AG20
cable_id = parts[4]     # DC075.4
```

## ERROR PATTERNS AND FIXES

| Error | Cause | Fix |
|-------|-------|-----|
| `name 'processing' is not defined` | Missing import | Add `import processing` (standalone, not from qgis.core) |
| `'QgsProject' object has no attribute 'X'` | Method doesn't exist | Check API reference — use correct method name |
| `Layer 'X' not found` | Wrong layer name | List available layers: `[l.name() for l in QgsProject.instance().mapLayers().values()]` |
| `Geometry is null` | Empty geometry | Skip with `if not f.geometry().isNull()` |
| `Invalid geometry` | Self-intersecting or broken | Run `native:fixgeometries` algorithm |
| `Field 'X' not found` | Wrong field name | List fields: `layer.fields().names()` |
| `Cannot commit changes` | Edit session issue | Call `layer.rollBack()` then retry |
