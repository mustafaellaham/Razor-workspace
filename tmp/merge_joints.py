# Merge all Distribution Joint POINT layers
import sys
import os
import subprocess
import sqlite3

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
import processing
from qgis.analysis import QgsNativeAlgorithms

qgs = QgsApplication([], False)
QgsApplication.setPrefixPath(qgis_home, True)
qgs.initQgis()

QgsApplication.processingRegistry().addProvider(QgsNativeAlgorithms())

project_path = r'C:\VUMATEL drive\all sites QGIS\all zones  CRC35\New all zones s35\New all zones s35\all zones s35.qgz'
project = QgsProject.instance()
project.read(project_path)

# Find all Distribution Joint POINT layers
joint_layers = []
for child in project.layerTreeRoot().findLayers():
    layer = child.layer()
    if layer and hasattr(layer, 'geometryType'):
        name_lower = layer.name().lower()
        if (layer.geometryType() == 0 and 
            'distribution' in name_lower and
            'joint' in name_lower and
            'all Distribution' not in layer.name()):
            joint_layers.append(layer)
            print(f"[FOUND] {layer.name()} - {layer.featureCount()} features")

print(f"\nTotal: {len(joint_layers)} joint layers")

if len(joint_layers) == 0:
    print("No layers found!")
    qgs.exitQgis()
    sys.exit(1)

# Output path
output_path = r'C:\VUMATEL drive\all sites QGIS\all zones  CRC35\New all zones s35\New all zones s35\all_Distribution_joints_merged.gpkg'

if os.path.exists(output_path):
    os.remove(output_path)

# Merge using processing
result = processing.run("native:mergevectorlayers", {
    'LAYERS': joint_layers,
    'CRS': None,
    'OUTPUT': output_path
})

print(f"\n[OK] Created: {output_path}")

# Check current layer name
conn = sqlite3.connect(output_path)
cursor = conn.cursor()
cursor.execute("SELECT table_name FROM gpkg_contents WHERE data_type = 'features'")
old_name = cursor.fetchone()[0]
conn.close()

print(f"Current internal layer name: '{old_name}'")

# Use ogr2ogr to rename
ogr2ogr = r'C:\Program Files\QGIS 3.44.11\bin\ogr2ogr.exe'

if old_name != 'all Distribution joints':
    temp_path = output_path + '.tmp'
    
    cmd = [
        ogr2ogr,
        '-f', 'GPKG',
        temp_path,
        output_path,
        old_name,
        '-nln', 'all Distribution joints'
    ]
    
    subprocess.run(cmd, check=True, capture_output=True)
    os.remove(output_path)
    os.rename(temp_path, output_path)
    print(f"[OK] Renamed internal layer to 'all Distribution joints'")

# Verify
conn = sqlite3.connect(output_path)
cursor = conn.cursor()
cursor.execute("SELECT table_name FROM gpkg_contents WHERE data_type = 'features'")
new_name = cursor.fetchone()[0]
cursor.execute("SELECT COUNT(*) FROM \"all Distribution joints\"")
count = cursor.fetchone()[0]
conn.close()

print(f"[OK] Final layer name: '{new_name}'")
print(f"[OK] Feature count: {count}")
print(f"\nDrag this file into QGIS: all_Distribution_joints_merged.gpkg")

qgs.exitQgis()
