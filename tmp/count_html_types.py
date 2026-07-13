# Search HTML description for type 8 and type 9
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
count_1_8_name = 0
count_1_9_name = 0
count_1_8_html = 0
count_1_9_html = 0
already_counted_1_8 = 0
already_counted_1_9 = 0

# Sample some descriptions to understand the format
samples = []

for feature in layer.getFeatures():
    name = str(feature.attribute('Name') or '')
    desc = str(feature.attribute('description') or '')
    
    has_1_8_name = '_1:8' in name or name.endswith('_1:8')
    has_1_9_name = '_1:9' in name or name.endswith('_1:9')
    
    # Search HTML description for type info
    # Look for patterns like: <td>Type</td><td>8</td> or "type 8" or similar
    has_1_8_html = False
    has_1_9_html = False
    
    # Check for various type patterns in HTML
    desc_lower = desc.lower()
    if '>type<' in desc_lower or 'type' in desc_lower:
        # Pattern: Type followed by 8 or 9 in the HTML
        # Look for: Type...8 or Type...9
        if re.search(r'type[^\d]*(8)[^\d]', desc_lower) or re.search(r'type[^\d]*>\s*(8)\s*<', desc_lower):
            has_1_8_html = True
        if re.search(r'type[^\d]*(9)[^\d]', desc_lower) or re.search(r'type[^\d]*>\s*(9)\s*<', desc_lower):
            has_1_9_html = True
        
        # Also check for content attribute patterns
        if 'content="8"' in desc_lower or 'content=\"8\"' in desc or '>8<' in desc:
            # But make sure it's near a Type reference
            if '>type<' in desc_lower or 'type' in desc_lower:
                has_1_8_html = True
        if 'content="9"' in desc_lower or 'content=\"9\"' in desc or '>9<' in desc:
            if '>type<' in desc_lower or 'type' in desc_lower:
                has_1_9_html = True
    
    # Also look for explicit "1:8" or "1:9" in description
    if '1:8' in desc or '1/8' in desc:
        has_1_8_html = True
    if '1:9' in desc or '1/9' in desc:
        has_1_9_html = True
    
    if has_1_8_name:
        count_1_8_name += 1
    elif has_1_8_html:
        count_1_8_html += 1
    
    if has_1_9_name:
        count_1_9_name += 1
    elif has_1_9_html:
        count_1_9_html += 1
    
    # Collect samples for unmatched features
    if not has_1_8_name and not has_1_9_name and not has_1_8_html and not has_1_9_html and len(samples) < 10:
        samples.append((name, desc))

print(f"=== Distribution Joints Count ===")
print(f"Total: {total}")
print(f"")
print(f"Type 1:8 from NAME: {count_1_8_name}")
print(f"Type 1:8 from HTML: {count_1_8_html}")
print(f"Type 1:9 from NAME: {count_1_9_name}")
print(f"Type 1:9 from HTML: {count_1_9_html}")
print(f"")
print(f"=== TOTAL ===")
print(f"Type 1:8: {count_1_8_name + count_1_8_html}")
print(f"Type 1:9: {count_1_9_name + count_1_9_html}")
print(f"Total typed: {count_1_8_name + count_1_8_html + count_1_9_name + count_1_9_html}")
print(f"Unmatched: {total - (count_1_8_name + count_1_8_html + count_1_9_name + count_1_9_html)}")

if samples:
    print(f"\nSample unmatched descriptions:")
    for name, desc in samples[:3]:
        print(f"\nName: {name}")
        print(f"Desc: {desc[:500]}")
        print("-" * 40)

qgs.exitQgis()
