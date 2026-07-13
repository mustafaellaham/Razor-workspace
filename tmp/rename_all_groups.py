# Rename all groups - final run with exact name matching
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
print(f"\nRenaming groups...")
print("=" * 80)

def get_short_name(name):
    """Extract short name from group name."""
    # Already short format
    if re.match(r'^[A-Z]{3}_Z\d{1,2}$', name):
        return None
    
    # Pattern 1: _XXX_Z01 (underscore before and after site code)
    match = re.search(r'_([A-Z]{3})_Z(\d{1,2})', name)
    if match:
        return f"{match.group(1)}_Z{match.group(2)}"
    
    # Pattern 2: _XXXZ1 or _XXXZ01 (no underscore before Z)
    match = re.search(r'_([A-Z]{3})Z(\d{1,2})', name)
    if match:
        return f"{match.group(1)}_Z{match.group(2)}"
    
    return None

groups_to_rename = []

def scan_and_rename(node, depth=0):
    global groups_to_rename
    for child in node.children():
        if isinstance(child, QgsLayerTreeGroup):
            name = child.name()
            short_name = get_short_name(name)
            if short_name:
                groups_to_rename.append((child, name, short_name))
            scan_and_rename(child, depth + 1)

scan_and_rename(project.layerTreeRoot())

# Do the renaming
renamed_count = 0
for group, old_name, new_name in groups_to_rename:
    group.setName(new_name)
    print(f"[RENAME] '{old_name}' -> '{new_name}'")
    renamed_count += 1

print(f"\nTotal renamed: {renamed_count}")

if renamed_count > 0:
    success = project.write()
    if success:
        print("[OK] Project saved successfully.")
    else:
        print("[ERROR] Failed to save project.")
else:
    print("No groups needed renaming.")

qgs.exitQgis()
