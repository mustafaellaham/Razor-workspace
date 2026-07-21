#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
QGIS FTTH Expert — call.py
==========================
OpenClaw skill entry point. Receives user requests, executes PyQGIS code locally.

Two modes:
1. SMART PARSE: Match natural language to pre-built FTTH operations (fast, reliable)
2. CODE EXECUTE: Run arbitrary PyQGIS code in QGIS Python environment

Author: Mustafa M M Elaham
"""

import sys
import os
import subprocess
import tempfile
import json
import re
from pathlib import Path

# ============================================================================
# CONFIGURATION — QGIS Python Path
# ============================================================================

def find_qgis_python():
    """Auto-detect QGIS Python executable on Windows."""
    possible_paths = [
        r"C:\Program Files\QGIS 3.44\bin\python.exe",
        r"C:\Program Files\QGIS 3.40\bin\python.exe",
        r"C:\Program Files\QGIS 3.28\bin\python.exe",
        r"C:\OSGeo4W\bin\python.exe",
        r"C:\OSGeo4W64\bin\python.exe",
    ]
    # Also check environment variable
    if "QGIS_PYTHON" in os.environ:
        return os.environ["QGIS_PYTHON"]
    # Check Program Files for any QGIS version
    pf = os.environ.get("ProgramFiles", r"C:\Program Files")
    if os.path.exists(pf):
        for entry in os.listdir(pf):
            if entry.lower().startswith("qgis"):
                candidate = os.path.join(pf, entry, "bin", "python.exe")
                if os.path.exists(candidate):
                    return candidate
    # Try default paths
    for p in possible_paths:
        if os.path.exists(p):
            return p
    return None

QGIS_PYTHON = find_qgis_python()


# ============================================================================
# SMART COMMAND PARSER
# ============================================================================

def parse_layer_names(text):
    """Extract quoted layer names from text."""
    names = re.findall(r'"([^"]+)"', text)
    if not names:
        names = re.findall(r"'([^']+)'", text)
    return names


def parse_number(text, default):
    """Extract first number from text."""
    nums = re.findall(r'\b(\d+\.?\d*)\b', text)
    return float(nums[0]) if nums else default


def smart_parse(user_input):
    """Parse natural language into PyQGIS code for common FTTH operations.
    Returns (code_string, description) or (None, None) if no match.
    """
    ui = user_input.lower()
    layers = parse_layer_names(user_input)
    
    # --- COUNT POINTS NEAR LINES ---
    if any(k in ui for k in ['count points near', 'points near lines', 'within distance', 'points within']):
        if len(layers) >= 2:
            dist = parse_number(ui, 5.0)
            return (f"""import processing
from qgis.core import QgsProject
points = QgsProject.instance().mapLayersByName('{layers[0]}')[0]
lines = QgsProject.instance().mapLayersByName('{layers[1]}')[0]
points.removeSelection()
processing.run("native:selectbylocation", {{
    'INPUT': points, 'PREDICATE': [10], 'INTERSECT': lines,
    'DISTANCE': {dist}, 'METHOD': 0
}})
count = points.selectedFeatureCount()
points.removeSelection()
print(f"=== {{count}} points in '{layers[0]}' within {dist}m of '{layers[1]}' ===")
""", f"Count points near lines ({dist}m tolerance)")
    
    # --- COUNT POINTS INSIDE POLYGONS ---
    if any(k in ui for k in ['count points inside', 'points inside polygon', 'points in polygon']):
        if len(layers) >= 2:
            return (f"""import processing
from qgis.core import QgsProject
points = QgsProject.instance().mapLayersByName('{layers[0]}')[0]
polygons = QgsProject.instance().mapLayersByName('{layers[1]}')[0]
points.removeSelection()
processing.run("native:selectbylocation", {{
    'INPUT': points, 'PREDICATE': [6], 'INTERSECT': polygons, 'METHOD': 0
}})
count = points.selectedFeatureCount()
points.removeSelection()
print(f"=== {{count}} points inside '{layers[1]}' ===")
""", "Count points inside polygons")
    
    # --- FIND POINTS OUTSIDE POLYGONS ---
    if any(k in ui for k in ['find points outside', 'points outside', 'outside polygon', 'not inside']):
        if len(layers) >= 2:
            return (f"""import processing
from qgis.core import QgsProject
points = QgsProject.instance().mapLayersByName('{layers[0]}')[0]
polygons = QgsProject.instance().mapLayersByName('{layers[1]}')[0]
points.removeSelection()
processing.run("native:selectbylocation", {{
    'INPUT': points, 'PREDICATE': [6], 'INTERSECT': polygons, 'METHOD': 0
}})
total = points.featureCount()
inside = points.selectedFeatureCount()
outside = total - inside
points.removeSelection()
print(f"=== {{outside}}/{{total}} points in '{layers[0]}' OUTSIDE '{layers[1]}' ({{inside}} inside) ===")
""", "Find points outside polygons")
    
    # --- ADD LENGTH COLUMN ---
    if any(k in ui for k in ['add length', 'calculate length', 'measure length', 'length column', 'cable length']):
        if len(layers) >= 1:
            col = 'length_m'
            return (f"""import processing
from qgis.core import QgsProject
layer = QgsProject.instance().mapLayersByName('{layers[0]}')[0]
result = processing.run("native:fieldcalculator", {{
    'INPUT': layer, 'FIELD_NAME': '{col}', 'FIELD_TYPE': 2,
    'FIELD_LENGTH': 10, 'FIELD_PRECISION': 2, 'FORMULA': '$length',
    'OUTPUT': 'memory:with_length'
}})
new_layer = result['OUTPUT']
new_layer.setName('{layers[0]}_with_length')
QgsProject.instance().addMapLayer(new_layer)
total = sum(f.geometry().length() for f in new_layer.getFeatures())
print(f"=== Added '{col}' to '{layers[0]}'. Total: {{total:.2f}}m ===")
""", "Add length column")
    
    # --- TOTAL LENGTH ---
    if any(k in ui for k in ['total length', 'sum length', 'total cable']):
        if len(layers) >= 1:
            return (f"""from qgis.core import QgsProject
layer = QgsProject.instance().mapLayersByName('{layers[0]}')[0]
total = sum(f.geometry().length() for f in layer.getFeatures())
print(f"=== Total length of '{layers[0]}': {{total:.2f}} meters ===")
""", "Calculate total length")
    
    # --- CHECK SNAPPING ---
    if any(k in ui for k in ['check snapping', 'snap check', 'are points snapped']):
        if len(layers) >= 2:
            tol = parse_number(ui, 1.0)
            return (f"""import processing
from qgis.core import QgsProject
points = QgsProject.instance().mapLayersByName('{layers[0]}')[0]
lines = QgsProject.instance().mapLayersByName('{layers[1]}')[0]
points.removeSelection()
processing.run("native:selectbylocation", {{
    'INPUT': points, 'PREDICATE': [10], 'INTERSECT': lines,
    'DISTANCE': {tol}, 'METHOD': 0
}})
snapped = points.selectedFeatureCount()
total = points.featureCount()
unsnapped = total - snapped
pct = (snapped/total*100) if total > 0 else 0
points.removeSelection()
print(f"=== SNAP CHECK ({tol}m): {{snapped}}/{{total}} snapped ({{pct:.1f}}%), {{unsnapped}} UNSNAPPED ===")
""", f"Check snapping ({tol}m tolerance)")
    
    # --- SNAP POINTS TO LINES ---
    if any(k in ui for k in ['snap points', 'snap to lines', 'snap point']):
        if len(layers) >= 2:
            tol = parse_number(ui, 10.0)
            return (f"""import processing
from qgis.core import QgsProject
points = QgsProject.instance().mapLayersByName('{layers[0]}')[0]
lines = QgsProject.instance().mapLayersByName('{layers[1]}')[0]
result = processing.run("native:snapgeometries", {{
    'INPUT': points, 'REFERENCE_LAYER': lines,
    'TOLERANCE': {tol}, 'BEHAVIOR': 0, 'OUTPUT': 'memory:snapped'
}})
snapped = result['OUTPUT']
snapped.setName('{layers[0]}_snapped')
QgsProject.instance().addMapLayer(snapped)
print(f"=== Snapped {{snapped.featureCount()}} points to lines ===")
""", f"Snap points to lines ({tol}m)")
    
    # --- DUPLICATE NAMES ---
    if any(k in ui for k in ['duplicate name', 'duplicate names', 'check duplicate name', 'find duplicate']):
        if len(layers) >= 2:
            return (f"""from qgis.core import QgsProject
from collections import Counter
layer = QgsProject.instance().mapLayersByName('{layers[0]}')[0]
values = [str(f['{layers[1]}']) for f in layer.getFeatures() if f['{layers[1]}']]
counts = Counter(values)
dups = {{k: v for k, v in counts.items() if v > 1}}
if dups:
    print(f"WARNING: {{len(dups)}} duplicate values in '{layers[1]}':")
    for val, count in sorted(dups.items(), key=lambda x: -x[1])[:10]:
        print(f"  '{{val}}': {{count}} times")
else:
    print(f"OK: No duplicates in '{layers[1]}'")
""", "Find duplicate names")
    
    # --- CHECK GEOMETRY VALIDITY ---
    if any(k in ui for k in ['check geometry', 'validate geometry', 'geometry valid']):
        if len(layers) >= 1:
            return (f"""from qgis.core import QgsProject
layer = QgsProject.instance().mapLayersByName('{layers[0]}')[0]
invalid = []
for f in layer.getFeatures():
    if not f.geometry().isGeosValid():
        invalid.append(f.id())
if invalid:
    print(f"WARNING: {{len(invalid)}} invalid geometries: {{invalid[:20]}}")
else:
    print(f"OK: All {{layer.featureCount()}} geometries valid")
""", "Check geometry validity")
    
    # --- FIX GEOMETRY ---
    if any(k in ui for k in ['fix geometry', 'fix invalid']):
        if len(layers) >= 1:
            return (f"""import processing
from qgis.core import QgsProject
layer = QgsProject.instance().mapLayersByName('{layers[0]}')[0]
result = processing.run("native:fixgeometries", {{
    'INPUT': layer, 'OUTPUT': 'memory:fixed'
}})
fixed = result['OUTPUT']
fixed.setName('{layers[0]}_fixed')
QgsProject.instance().addMapLayer(fixed)
print(f"=== Fixed geometries saved to '{{fixed.name()}}' ===")
""", "Fix invalid geometries")
    
    # --- PAD NUMBERS ---
    if any(k in ui for k in ['pad numbers', 'zero pad', 'leading zeros', '4 digit', '3 digit to 4']):
        if len(layers) >= 2:
            digits = int(parse_number(ui, 4))
            return (f"""import re
from qgis.core import QgsProject
layer = QgsProject.instance().mapLayersByName('{layers[0]}')[0]
layer.startEditing()
idx = layer.fields().indexOf('{layers[1]}')
updated = 0
for f in layer.getFeatures():
    old_val = f['{layers[1]}'] or ''
    new_val = re.sub(r'\\((\\d+)', lambda m: f"({{m.group(1).zfill({digits})}}", str(old_val))
    if new_val != old_val:
        layer.changeAttributeValue(f.id(), idx, new_val)
        updated += 1
layer.commitChanges()
print(f"=== Padded {{updated}} features in '{layers[1]}' to {digits} digits ===")
""", f"Pad numbers to {digits} digits")
    
    # --- STYLE GREEN ---
    if any(k in ui for k in ['style green', 'green zones', 'coverage style']):
        if len(layers) >= 1:
            return (f"""from qgis.core import QgsProject, QgsFillSymbol
layer = QgsProject.instance().mapLayersByName('{layers[0]}')[0]
symbol = QgsFillSymbol.createSimple({{'color': '#90EE90', 'outline_color': '#4CAF50', 'outline_width': '0.8'}})
symbol.setOpacity(0.35)
layer.renderer().setSymbol(symbol)
layer.triggerRepaint()
print(f"=== Styled '{{layer.name()}}' as green zone ===")
""", "Style as green zone")
    
    # --- STYLE YELLOW LINE ---
    if any(k in ui for k in ['style yellow', 'yellow lines', 'fiber style']):
        if len(layers) >= 1:
            return (f"""from qgis.core import QgsProject, QgsLineSymbol
layer = QgsProject.instance().mapLayersByName('{layers[0]}')[0]
symbol = QgsLineSymbol.createSimple({{'color': '#FFD700', 'width': '2'}})
layer.renderer().setSymbol(symbol)
layer.triggerRepaint()
print(f"=== Styled '{{layer.name()}}' as yellow line ===")
""", "Style as yellow line")
    
    # --- STYLE SPLITTER ---
    if any(k in ui for k in ['style splitter', 'splitter style', 'yellow triangle']):
        if len(layers) >= 1:
            return (f"""from qgis.core import QgsProject, QgsMarkerSymbol
layer = QgsProject.instance().mapLayersByName('{layers[0]}')[0]
symbol = QgsMarkerSymbol.createSimple({{'name': 'triangle', 'color': '#FFEB3B', 'size': '6'}})
layer.renderer().setSymbol(symbol)
layer.triggerRepaint()
print(f"=== Styled '{{layer.name()}}' as splitter ===")
""", "Style as splitter")
    
    # --- STYLE WHITE ---
    if any(k in ui for k in ['style white', 'white color', 'white fill']):
        if len(layers) >= 1:
            return (f"""from qgis.core import QgsProject, QgsFillSymbol
layer = QgsProject.instance().mapLayersByName('{layers[0]}')[0]
symbol = QgsFillSymbol.createSimple({{'color': 'white'}})
layer.renderer().setSymbol(symbol)
layer.triggerRepaint()
print(f"=== Styled '{{layer.name()}}' as white ===")
""", "Style as white")
    
    # --- BUFFER ---
    if any(k in ui for k in ['buffer', 'create buffer']):
        if len(layers) >= 1:
            dist = parse_number(ui, 50.0)
            return (f"""import processing
from qgis.core import QgsProject
layer = QgsProject.instance().mapLayersByName('{layers[0]}')[0]
result = processing.run("native:buffer", {{
    'INPUT': layer, 'DISTANCE': {dist}, 'SEGMENTS': 16,
    'END_CAP_STYLE': 0, 'JOIN_STYLE': 0, 'MITER_LIMIT': 2,
    'DISSOLVE': False, 'OUTPUT': 'memory:buffer'
}})
buf = result['OUTPUT']
buf.setName('{layers[0]}_buffer_{int(dist)}m')
QgsProject.instance().addMapLayer(buf)
print(f"=== Created {dist}m buffer ===")
""", f"Create {dist}m buffer")
    
    # --- EXTRACT START/END ---
    if any(k in ui for k in ['extract start', 'extract end', 'start and end', 'vertices from lines']):
        if len(layers) >= 1:
            return (f"""import processing
from qgis.core import QgsProject
lines = QgsProject.instance().mapLayersByName('{layers[0]}')[0]
result = processing.run("native:extractvertices", {{
    'INPUT': lines, 'VERTICES': '0', 'OUTPUT': 'memory:start'
}})
starts = result['OUTPUT']
starts.setName('{layers[0]}_start')
QgsProject.instance().addMapLayer(starts)
result = processing.run("native:extractvertices", {{
    'INPUT': lines, 'VERTICES': '-1', 'OUTPUT': 'memory:end'
}})
ends = result['OUTPUT']
ends.setName('{layers[0]}_end')
QgsProject.instance().addMapLayer(ends)
print(f"=== Created {{starts.featureCount()}} start and {{ends.featureCount()}} end points ===")
""", "Extract start/end points")
    
    # --- SPLITTER RATIO ---
    if any(k in ui for k in ['splitter ratio', 'calculate splitter']):
        if len(layers) >= 1:
            return (f"""from qgis.core import QgsProject, QgsField
from qgis.PyQt.QtCore import QVariant
layer = QgsProject.instance().mapLayersByName('{layers[0]}')[0]
layer.startEditing()
if 'splitter_ratio' not in layer.fields().names():
    layer.addAttribute(QgsField('splitter_ratio', QVariant.Int))
idx = layer.fields().indexOf('splitter_ratio')
for f in layer.getFeatures():
    count = f['demand_count'] or 0
    ratio = 2 if count<=2 else 4 if count<=4 else 8 if count<=8 else 16 if count<=16 else 32 if count<=32 else 64 if count<=64 else 128
    layer.changeAttributeValue(f.id(), idx, ratio)
layer.commitChanges()
print(f"=== Added splitter_ratio to '{layers[0]}' ===")
""", "Calculate splitter ratios")
    
    # --- LIST LAYERS ---
    if any(k in ui for k in ['list layers', 'show layers', 'what layers', 'list all layers']):
        return ("""from qgis.core import QgsProject
for lid, layer in QgsProject.instance().mapLayers().items():
    geom = 'Unknown'
    if hasattr(layer, 'geometryType'):
        types = {0: 'Point', 1: 'LineString', 2: 'Polygon'}
        geom = types.get(layer.geometryType(), 'Other')
    print(f"  - {layer.name()} | {geom} | {layer.featureCount()} features | {layer.crs().authid()}")
""", "List all layers")
    
    # --- JOIN ATTRIBUTES BY LOCATION ---
    if any(k in ui for k in ['join attributes', 'spatial join', 'join by location']):
        if len(layers) >= 2:
            return (f"""import processing
from qgis.core import QgsProject
target = QgsProject.instance().mapLayersByName('{layers[0]}')[0]
join_layer = QgsProject.instance().mapLayersByName('{layers[1]}')[0]
result = processing.run("native:joinattributesbylocation", {{
    'INPUT': target, 'JOIN': join_layer, 'PREDICATE': [0],
    'JOIN_FIELDS': [], 'METHOD': 0, 'DISCARD_NONMATCHING': False,
    'PREFIX': '', 'OUTPUT': 'memory:joined'
}})
joined = result['OUTPUT']
joined.setName('{layers[0]}_joined')
QgsProject.instance().addMapLayer(joined)
print(f"=== Joined {{joined.featureCount()}} features ===")
""", "Spatial join")
    
    # No match
    return None, None


# ============================================================================
# CODE EXECUTION ENGINE
# ============================================================================

def execute_in_qgis(code):
    """Execute PyQGIS code using QGIS Python environment.
    Returns (stdout, stderr, success)
    """
    if not QGIS_PYTHON:
        return "", "ERROR: QGIS Python not found. Install QGIS 3.28+ or set QGIS_PYTHON env variable.", False
    
    # Write code to temp file
    script_content = f"""# Auto-generated QGIS script
import sys
sys.path.insert(0, r'{os.path.dirname(QGIS_PYTHON)}')
sys.path.insert(0, r'{os.path.dirname(QGIS_PYTHON)}\python\plugins')

# Import qgis modules
import qgis
from qgis.core import *
from qgis.PyQt.QtCore import QVariant

# Initialize QGIS (minimal)
qgs = QgsApplication([], False)
QgsApplication.setPrefixPath(r'{os.path.dirname(os.path.dirname(QGIS_PYTHON))}', True)
qgs.initQgis()

# User code
{code}

# Cleanup
qgs.exitQgis()
"""
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False, encoding='utf-8') as f:
        f.write(script_content)
        script_path = f.name
    
    try:
        result = subprocess.run(
            [QGIS_PYTHON, script_path],
            capture_output=True, text=True, timeout=60
        )
        return result.stdout, result.stderr, result.returncode == 0
    except subprocess.TimeoutExpired:
        return "", "ERROR: Script timed out after 60 seconds", False
    except Exception as e:
        return "", f"ERROR: {e}", False
    finally:
        try:
            os.unlink(script_path)
        except:
            pass


# ============================================================================
# MAIN ENTRY POINT
# ============================================================================

def main():
    """Entry point called by OpenClaw."""
    # Get user input from args or stdin
    if len(sys.argv) > 1:
        user_input = ' '.join(sys.argv[1:])
    else:
        user_input = sys.stdin.read().strip()
    
    if not user_input:
        print("Usage: python call.py 'your QGIS request'")
        return
    
    # Check if input is raw PyQGIS code (starts with import or from)
    is_raw_code = user_input.strip().startswith(('import ', 'from '))
    
    if is_raw_code:
        # Execute raw code directly
        print(f"[EXECUTING RAW CODE]")
        stdout, stderr, success = execute_in_qgis(user_input)
    else:
        # Try smart parse
        code, desc = smart_parse(user_input)
        
        if code:
            print(f"[SMART PARSE: {desc}]")
            stdout, stderr, success = execute_in_qgis(code)
        else:
            print(f"[NO SMART MATCH] Could not parse: '{user_input}'")
            print("Try quoting layer names, e.g.: count points near 'poles' 'cables'")
            return
    
    # Output results
    if stdout:
        print(stdout)
    if stderr:
        if "error" in stderr.lower() or "exception" in stderr.lower():
            print(f"[ERROR] {stderr}")
        else:
            print(f"[INFO] {stderr}")
    
    if not stdout and not stderr:
        print("[DONE] Command executed successfully (no output)")


if __name__ == "__main__":
    main()
