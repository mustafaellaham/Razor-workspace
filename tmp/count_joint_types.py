# Count 1:8 and 1:9 distribution joints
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

# Load the merged joints layer
gpkg_path = r'C:\VUMATEL drive\all sites QGIS\all zones  CRC35\New all zones s35\New all zones s35\all_Distribution_joints_merged.gpkg'
layer = QgsVectorLayer(gpkg_path + '|layername=all Distribution joints', 'joints', 'ogr')

if not layer.isValid():
    print("[ERROR] Failed to load layer!")
    qgs.exitQgis()
    sys.exit(1)

print(f"Layer loaded: '{layer.name()}' with {layer.featureCount()} features")
print(f"Fields: {[f.name() for f in layer.fields()]}")
print("=" * 60)

# Count by name column (pattern _1:8 or _1:9 at end)
count_1_8_by_name = 0
count_1_9_by_name = 0

# Count by HTML/description
count_1_8_by_html = 0
count_1_9_by_html = 0

# Track unmatched for analysis
unmatched = []

for feature in layer.getFeatures():
    name = feature.attribute('name') or ''
    desc = feature.attribute('description') or ''
    
    name_matched = False
    
    # Check name column for _1:8 or _1:9
    if '_1:8' in name or name.endswith('_1:8'):
        count_1_8_by_name += 1
        name_matched = True
    elif '_1:9' in name or name.endswith('_1:9'):
        count_1_9_by_name += 1
        name_matched = True
    
    # Check HTML/description for type 8 or type 9
    html_matched = False
    desc_lower = str(desc).lower()
    
    if 'type 8' in desc_lower or '1:8' in desc_lower:
        count_1_8_by_html += 1
        html_matched = True
    elif 'type 9' in desc_lower or '1:9' in desc_lower:
        count_1_9_by_html += 1
        html_matched = True
    
    if not name_matched and not html_matched:
        unmatched.append((name, desc[:100] if desc else ''))

print(f"\n=== COUNTS ===")
print(f"By NAME column (_1:8 / _1:9 pattern):")
print(f"  Type 1:8: {count_1_8_by_name}")
print(f"  Type 1:9: {count_1_9_by_name}")
print(f"\nBy HTML/DESCRIPTION column ('type 8' / 'type 9'):")
print(f"  Type 1:8: {count_1_8_by_html}")
print(f"  Type 1:9: {count_1_9_by_html}")

# Combined (use name as primary, HTML as fallback)
combined_1_8 = count_1_8_by_name
combined_1_9 = count_1_9_by_name

# If name method found nothing, try HTML
if combined_1_8 == 0 and combined_1_9 == 0:
    combined_1_8 = count_1_8_by_html
    combined_1_9 = count_1_9_by_html

print(f"\n=== TOTAL (best estimate) ===")
print(f"  Type 1:8: {combined_1_8}")
print(f"  Type 1:9: {combined_1_9}")
print(f"  Total matched: {combined_1_8 + combined_1_9}")
print(f"  Unmatched: {len(unmatched)}")

if unmatched and len(unmatched) <= 20:
    print(f"\nSample unmatched:")
    for name, desc in unmatched[:10]:
        print(f"  name='{name}', desc='{desc[:80]}...'")

qgs.exitQgis()
