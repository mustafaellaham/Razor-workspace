# List all unknown distribution joints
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

gpkg_path = r'C:\VUMATEL drive\all sites QGIS\all zones  CRC35\New all zones s35\New all zones s35\all_Distribution_joints_merged.gpkg'
layer = QgsVectorLayer(gpkg_path + '|layername=all Distribution joints', 'joints', 'ogr')

def get_type(name, desc):
    if '_1:8' in name or name.endswith('_1:8'):
        return '1:8'
    elif '_1:9' in name or name.endswith('_1:9'):
        return '1:9'
    
    desc_lower = desc.lower()
    if re.search(r'>type</td>\s*<td>\s*8\s*</td>', desc_lower):
        return '1:8'
    if re.search(r'>type</td>\s*<td>\s*9\s*</td>', desc_lower):
        return '1:9'
    if 'type" content="8"' in desc_lower or 'type" content=\"8\"' in desc:
        return '1:8'
    if 'type" content="9"' in desc_lower or 'type" content=\"9\"' in desc:
        return '1:9'
    if re.search(r'type\s*[:=]?\s*\b8\b', desc_lower):
        return '1:8'
    if re.search(r'type\s*[:=]?\s*\b9\b', desc_lower):
        return '1:9'
    
    if 'M8/M16' in name:
        return 'M8/M16'
    
    return 'unknown'

print(f"{'#':<4} {'Name':<30} {'Type'}")
print("=" * 60)

unknown_count = 0
for i, feature in enumerate(layer.getFeatures(), 1):
    name = str(feature.attribute('Name') or '')
    desc = str(feature.attribute('description') or '')
    
    joint_type = get_type(name, desc)
    
    if joint_type == 'unknown':
        unknown_count += 1
        print(f"{unknown_count:<4} {name:<30} {joint_type}")
        # Also show a snippet of the description
        desc_clean = desc.replace('\n', ' ').replace('\r', ' ')[:200]
        print(f"     Desc: {desc_clean}")
        print()

print(f"\nTotal unknown: {unknown_count}")

qgs.exitQgis()
