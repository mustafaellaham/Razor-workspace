# Merge Distribution layers directly to GeoPackage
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
print(f"\nSearching for 'Distribution' LINE layers...")
print("=" * 80)

# Find all Distribution line layers
distribution_layers = []

def find_distribution_layers(node):
    for child in node.children():
        if isinstance(child, QgsLayerTreeGroup):
            find_distribution_layers(child)
        elif isinstance(child, QgsLayerTreeLayer):
            layer = child.layer()
            if layer and hasattr(layer, 'geometryType'):
                if (layer.geometryType() == 1 and 
                    'Distribution' in layer.name() and
                    'joint' not in layer.name().lower()):
                    distribution_layers.append(layer)
                    print(f"  [FOUND] {layer.name()} - {layer.featureCount()} features")

find_distribution_layers(project.layerTreeRoot())

print(f"\nTotal: {len(distribution_layers)} layers")

if len(distribution_layers) == 0:
    print("No layers found!")
    qgs.exitQgis()
    sys.exit(1)

# Output path
output_path = r'C:\VUMATEL drive\all sites QGIS\all zones  CRC35\New all zones s35\New all zones s35\all_Distribution.gpkg'

print(f"\nMerging to GeoPackage: {output_path}")

# Remove existing file if exists
if os.path.exists(output_path):
    os.remove(output_path)
    print("Removed existing file.")

# Merge directly to GeoPackage
result = processing.run("native:mergevectorlayers", {
    'LAYERS': distribution_layers,
    'CRS': None,
    'OUTPUT': output_path
})

merged = result['OUTPUT']
print(f"[OK] Created GeoPackage: {output_path}")
print(f"[OK] Total features: {merged.featureCount()}")

# Load the GeoPackage as a new layer and add to project
gpkg_layer = QgsVectorLayer(output_path, 'all Distribution', 'ogr')
if gpkg_layer.isValid():
    gpkg_layer.setName('all Distribution')
    project.addMapLayer(gpkg_layer)
    print(f"[OK] Added to project: '{gpkg_layer.name()}'")
else:
    print("[ERROR] Failed to load GeoPackage layer!")

# Save project
success = project.write()
if success:
    print("[OK] Project saved.")

qgs.exitQgis()
