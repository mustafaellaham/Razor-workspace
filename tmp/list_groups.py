# List all groups and plan renames
import sys
import os
import re

qgis_home = r'C:\Program Files\QGIS 3.44.11'
qgis_python = r'C:\Program Files\QGIS 3.44.11\apps\Python312'
qgis_app = r'C:\Program Files\QGIS 3.44.11\apps\qgis-ltr'

os.environ['PYTHONHOME'] = qgis_python
os.environ['PYTHONPATH'] = os.pathsep.join([
    os.path.join(qgis_app, 'python'),
    os.path.join(qgis_app, 'python', 'plugins'),
])
os.environ['PATH'] = os.pathsep.join([
    os.path.join(qgis_app, 'bin'),
    qgis_python,
    os.path.join(qgis_python, 'Scripts'),
    os.path.join(qgis_home, 'bin'),
    os.environ.get('PATH', '')
])

sys.path.insert(0, os.path.join(qgis_app, 'python'))
sys.path.insert(0, os.path.join(qgis_app, 'python', 'plugins'))

from qgis.core import *

qgs = QgsApplication([], False)
QgsApplication.setPrefixPath(qgis_home, True)
qgs.initQgis()

project_path = r'C:\VUMATEL drive\all sites QGIS\all zones  CRC35\New all zones s35\New all zones s35\all zones s35.qgz'
project = QgsProject.instance()
project.read(project_path)

print(f"Project loaded: {project.title() or project.fileName()}")
print(f"\nAnalyzing groups for rename...")
print("=" * 80)

groups_to_rename = []

def get_short_name(name):
    """Extract short name from group name."""
    # Already short format like MGR_Z01, MGR_Z02
    if re.match(r'^[A-Z]{3}_Z\d{1,2}$', name):
        return None  # Already correct format
    
    # Pattern 1: VTN_HHS_MKYZ1 or VTL_HSS_MKK_Z01 - extract site code before Z
    match = re.search(r'_([A-Z]{3})_Z(\d{1,2})\b', name)
    if match:
        return f"{match.group(1)}_Z{match.group(2)}"
    
    # Pattern 2: VTN_HHS_MKYZ1 (no underscore before Z)
    match = re.search(r'_([A-Z]{3})Z(\d)\b', name)
    if match:
        return f"{match.group(1)}_Z{match.group(2)}"
    
    # Pattern 3: Ga-Magowa Zone 2 → GMG_Z02
    if 'Ga-Magowa' in name:
        match = re.search(r'Zone\s+(\d+)', name)
        if match:
            zone = match.group(1)
            if len(zone) == 1:
                zone = f"0{zone}"
            return f"GMG_Z{zone}"
    
    return None

def scan_groups(node, depth=0):
    for child in node.children():
        if isinstance(child, QgsLayerTreeGroup):
            name = child.name()
            short_name = get_short_name(name)
            indent = "  " * depth
            if short_name:
                groups_to_rename.append((child, name, short_name))
                print(f"{indent}[RENAME] {name} -> {short_name}")
            else:
                print(f"{indent}[KEEP]   {name}")
            scan_groups(child, depth + 1)

scan_groups(project.layerTreeRoot())

print("\n" + "=" * 80)
print(f"\nTotal groups to rename: {len(groups_to_rename)}")

qgs.exitQgis()
