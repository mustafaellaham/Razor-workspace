# Save 'all Distribution' layer as GeoPackage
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
import processing
from qgis.analysis import QgsNativeAlgorithms

qgs = QgsApplication([], False)
QgsApplication.setPrefixPath(qgis_home, True)
qgs.initQgis()

QgsApplication.processingRegistry().addProvider(QgsNativeAlgorithms())

project_path = r'C:\VUMATEL drive\all sites QGIS\all zones  CRC35\New all zones s35\New all zones s35\all zones s35.qgz'
project = QgsProject.instance()
project.read(project_path)

print(f"Project loaded: {project.title() or project.fileName()}")

# Find 'all Distribution' layer
distribution_layers = project.mapLayersByName('all Distribution')
if not distribution_layers:
    print("[ERROR] Layer 'all Distribution' not found!")
    qgs.exitQgis()
    sys.exit(1)

layer = distribution_layers[0]
print(f"Found layer: '{layer.name()}' with {layer.featureCount()} features")

# Output path
output_path = r'C:\VUMATEL drive\all sites QGIS\all zones  CRC35\New all zones s35\New all zones s35\all_Distribution.gpkg'

print(f"\nExporting to GeoPackage...")
print(f"Output: {output_path}")

# Export as GeoPackage
result = processing.run("native:package", {
    'LAYERS': [layer],
    'OUTPUT': output_path,
    'OVERWRITE': True,
    'SAVE_STYLES': True,
    'SELECTED_FEATURES_ONLY': False,
    'EXPORT_RELATED_LAYERS': False
})

print(f"[OK] Exported to: {output_path}")

# Also save the project
success = project.write()
if success:
    print("[OK] Project saved.")

qgs.exitQgis()
