# Rename QGIS layer group
import sys
import os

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

# Load project
project_path = r'C:\VUMATEL drive\all sites QGIS\all zones  CRC35\New all zones s35\New all zones s35\all zones s35.qgz'
project = QgsProject.instance()
project.read(project_path)

print(f"Project loaded: {project.title() or project.fileName()}")

# Find and rename group
old_name = "VR_HHS_MGR_Z01_(MEGORING)_Rev0.04"
new_name = "MGR_Z01"

root = project.layerTreeRoot()

# Search recursively for the group
group = root.findGroup(old_name)

if group:
    group.setName(new_name)
    print(f"[OK] Group renamed: '{old_name}' -> '{new_name}'")
    
    # Save project
    success = project.write()
    if success:
        print("[OK] Project saved successfully.")
    else:
        print("[ERROR] Failed to save project.")
else:
    print(f"[ERROR] Group '{old_name}' not found in project.")
    print("\nAvailable groups:")
    def print_groups(node, depth=0):
        for child in node.children():
            if isinstance(child, QgsLayerTreeGroup):
                print(f"  {'  ' * depth}[G] {child.name()}")
                print_groups(child, depth + 1)
    print_groups(root)

qgs.exitQgis()
