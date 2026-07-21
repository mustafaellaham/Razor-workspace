# MEMORY.md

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
