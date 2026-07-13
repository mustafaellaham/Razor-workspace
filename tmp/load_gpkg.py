# Complete the GeoPackage creation and add to project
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

print(f"Project loaded: {project.title() or project.fileName()}")

# Check if GeoPackage exists
gpkg_path = r'C:\VUMATEL drive\all sites QGIS\all zones  CRC35\New all zones s35\New all zones s35\all_Distribution.gpkg'

if not os.path.exists(gpkg_path):
    print(f"[ERROR] File not found: {gpkg_path}")
    qgs.exitQgis()
    sys.exit(1)

print(f"GeoPackage found: {gpkg_path}")

# Load and check
gpkg_layer = QgsVectorLayer(gpkg_path, 'all Distribution', 'ogr')
if gpkg_layer.isValid():
    print(f"[OK] Layer loaded: '{gpkg_layer.name()}'")
    print(f"[OK] Feature count: {gpkg_layer.featureCount()}")
    print(f"[OK] CRS: {gpkg_layer.crs().authid()}")
    print(f"[OK] Geometry type: {QgsWkbTypes.geometryDisplayString(gpkg_layer.geometryType())}")
    
    # Add to project
    gpkg_layer.setName('all Distribution')
    project.addMapLayer(gpkg_layer)
    print(f"[OK] Added to project.")
    
    # Save project
    success = project.write()
    if success:
        print("[OK] Project saved.")
    else:
        print("[ERROR] Failed to save project.")
else:
    print("[ERROR] Failed to load GeoPackage layer!")

qgs.exitQgis()
