# Clean count of 1:8 and 1:9 distribution joints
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

total = layer.featureCount()
count_1_8 = 0
count_1_9 = 0
count_other = 0
name_endings = Counter()

for feature in layer.getFeatures():
    name = str(feature.attribute('Name') or '')
    
    if name.endswith('_1:8') or '_1:8' in name:
        count_1_8 += 1
    elif name.endswith('_1:9') or '_1:9' in name:
        count_1_9 += 1
    else:
        count_other += 1
        if '_' in name:
            ending = name.split('_')[-1]
            name_endings[ending] += 1

print(f"=== Distribution Joints Breakdown ===")
print(f"Total joints: {total}")
print(f"")
print(f"Type 1:8: {count_1_8}")
print(f"Type 1:9: {count_1_9}")
print(f"Other/No type in name: {count_other}")
print(f"")
print(f"Other name endings found:")
for ending, cnt in name_endings.most_common(10):
    print(f"  '{ending}': {cnt}")

qgs.exitQgis()
