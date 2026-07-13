# Re-check with corrected regex - DOTALL flag for multiline HTML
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

total = layer.featureCount()
count_1_8 = 0
count_1_9 = 0
count_m8_m16 = 0
count_unknown = 0

from_name_1_8 = 0
from_html_1_8 = 0
from_name_1_9 = 0
from_html_1_9 = 0

unknown_list = []

for feature in layer.getFeatures():
    name = str(feature.attribute('Name') or '')
    desc = str(feature.attribute('description') or '')
    
    joint_type = None
    source = None
    
    # 1. Check name first
    if '_1:8' in name or name.endswith('_1:8'):
        joint_type = '1:8'
        source = 'name'
        from_name_1_8 += 1
    elif '_1:9' in name or name.endswith('_1:9'):
        joint_type = '1:9'
        source = 'name'
        from_name_1_9 += 1
    # 2. Check HTML description - FIXED: use DOTALL for multiline
    else:
        desc_lower = desc.lower()
        
        # Pattern: <td>Type</td> ... <td>8</td> (across multiple lines)
        if re.search(r'<td>type</td>.*?<td>8</td>', desc_lower, re.DOTALL):
            joint_type = '1:8'
            source = 'html'
            from_html_1_8 += 1
        elif re.search(r'<td>type</td>.*?<td>9</td>', desc_lower, re.DOTALL):
            joint_type = '1:9'
            source = 'html'
            from_html_1_9 += 1
    
    # 3. Check for M8/M16 type
    if joint_type is None and 'M8/M16' in name:
        joint_type = 'M8/M16'
        count_m8_m16 += 1
    
    # Count
    if joint_type == '1:8':
        count_1_8 += 1
    elif joint_type == '1:9':
        count_1_9 += 1
    elif joint_type == 'M8/M16':
        count_m8_m16 += 1
    else:
        count_unknown += 1
        unknown_list.append((count_unknown, name, desc))

print(f"=== Distribution Joints - Corrected Count ===")
print(f"Total: {total}")
print(f"")
print(f"Type 1:8: {count_1_8}")
print(f"  - from name: {from_name_1_8}")
print(f"  - from HTML: {from_html_1_8}")
print(f"")
print(f"Type 1:9: {count_1_9}")
print(f"  - from name: {from_name_1_9}")
print(f"  - from HTML: {from_html_1_9}")
print(f"")
print(f"Type M8/M16: {count_m8_m16}")
print(f"Unknown: {count_unknown}")
print(f"")
print(f"Verification: {count_1_8 + count_1_9 + count_m8_m16 + count_unknown} = {total}")

if unknown_list:
    print(f"\n=== Still Unknown ({count_unknown}) ===")
    for num, name, desc in unknown_list:
        print(f"{num}. {name}")
        # Extract the Type row from HTML
        match = re.search(r'<td>type</td>.*?<td>(.*?)</td>', desc.lower(), re.DOTALL)
        if match:
            print(f"   Type value found: '{match.group(1).strip()}'")
        else:
            print(f"   No Type found in HTML")

qgs.exitQgis()
