# Create GeoPackage using ogr2ogr (handles FID conflicts properly)
import sys
import os
import subprocess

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

# Find all Distribution line layers
distribution_layers = []
for child in project.layerTreeRoot().findLayers():
    layer = child.layer()
    if layer and hasattr(layer, 'geometryType'):
        if (layer.geometryType() == 1 and 
            'Distribution' in layer.name() and
            'joint' not in layer.name().lower() and
            'all Distribution' not in layer.name()):
            distribution_layers.append(layer)

print(f"Found {len(distribution_layers)} layers")

# Merge using processing (handles FIDs properly)
output_path = r'C:\VUMATEL drive\all sites QGIS\all zones  CRC35\New all zones s35\New all zones s35\all_Distribution_active.gpkg'

# Remove existing
if os.path.exists(output_path):
    os.remove(output_path)

# Use native:mergevectorlayers directly to file
result = processing.run("native:mergevectorlayers", {
    'LAYERS': distribution_layers,
    'CRS': None,
    'OUTPUT': output_path
})

print(f"[OK] Created: {output_path}")

# Now rename the internal layer name using ogr2ogr
ogr2ogr = r'C:\Program Files\QGIS 3.44.11\apps\qgis-ltr\bin\ogr2ogr.exe'

# Check current layer name
import sqlite3
conn = sqlite3.connect(output_path)
cursor = conn.cursor()
cursor.execute("SELECT table_name FROM gpkg_contents WHERE data_type = 'features'")
old_name = cursor.fetchone()[0]
conn.close()

print(f"Current internal layer name: '{old_name}'")

# Use ogr2ogr to rename
if old_name != 'all_Distribution_active':
    temp_path = output_path + '.tmp'
    
    cmd = [
        ogr2ogr,
        '-f', 'GPKG',
        temp_path,
        output_path,
        old_name,
        '-nln', 'all_Distribution_active'
    ]
    
    subprocess.run(cmd, check=True)
    os.remove(output_path)
    os.rename(temp_path, output_path)
    print(f"[OK] Renamed internal layer to 'all_Distribution_active'")

# Verify
conn = sqlite3.connect(output_path)
cursor = conn.cursor()
cursor.execute("SELECT table_name FROM gpkg_contents WHERE data_type = 'features'")
new_name = cursor.fetchone()[0]
cursor.execute("SELECT COUNT(*) FROM all_Distribution_active")
count = cursor.fetchone()[0]
conn.close()

print(f"[OK] Final layer name: '{new_name}'")
print(f"[OK] Feature count: {count}")

qgs.exitQgis()
