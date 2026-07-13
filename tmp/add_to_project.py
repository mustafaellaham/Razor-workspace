# Add the GeoPackage layer directly to the project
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

project_path = r'C:\VUMATEL drive\all sites QGIS\all zones  CRC35\New all zones s35\New all zones s35\all zones s35.qgz'
project = QgsProject.instance()
project.read(project_path)

print(f"Project loaded")

# Path to the GeoPackage
gpkg_path = r'C:\VUMATEL drive\all sites QGIS\all zones  CRC35\New all zones s35\New all zones s35\all_Distribution_merged.gpkg'

if not os.path.exists(gpkg_path):
    print(f"[ERROR] File not found: {gpkg_path}")
    qgs.exitQgis()
    sys.exit(1)

# Load the GeoPackage layer
layer = QgsVectorLayer(gpkg_path + '|layername=all_Distribution_active', 'all Distribution_active', 'ogr')

if not layer.isValid():
    print("[ERROR] Failed to load layer!")
    qgs.exitQgis()
    sys.exit(1)

print(f"[OK] Loaded: '{layer.name()}' with {layer.featureCount()} features")

# Add to project
project.addMapLayer(layer)
print(f"[OK] Added to project")

# Save project
success = project.write()
if success:
    print("[OK] Project saved. Reopen QGIS to see the layer.")
else:
    print("[ERROR] Failed to save project.")

qgs.exitQgis()
