# Investigate unmatched joint names and descriptions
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
from collections import Counter

qgs = QgsApplication([], False)
QgsApplication.setPrefixPath(qgis_home, True)
qgs.initQgis()

gpkg_path = r'C:\VUMATEL drive\all sites QGIS\all zones  CRC35\New all zones s35\New all zones s35\all_Distribution_joints_merged.gpkg'
layer = QgsVectorLayer(gpkg_path + '|layername=all Distribution joints', 'joints', 'ogr')

# Collect all name endings and description patterns
name_endings = Counter()
desc_patterns = Counter()

for feature in layer.getFeatures():
    name = str(feature.attribute('Name') or '')
    desc = str(feature.attribute('description') or '')
    
    # Extract ending after last underscore
    if '_' in name:
        ending = name.split('_')[-1]
        name_endings[ending] += 1
    else:
        name_endings['(no underscore)'] += 1
    
    # Look for type patterns in description
    if 'type' in desc.lower():
        # Extract context around 'type'
        idx = desc.lower().find('type')
        context = desc[idx:idx+20].strip()
        desc_patterns[context] += 1

print("=== NAME ENDINGS (after last underscore) ===")
for ending, count in name_endings.most_common(30):
    print(f"  '{ending}': {count}")

print(f"\n=== DESCRIPTION 'type' CONTEXT ===")
for pattern, count in desc_patterns.most_common(20):
    print(f"  '{pattern}': {count}")

qgs.exitQgis()
