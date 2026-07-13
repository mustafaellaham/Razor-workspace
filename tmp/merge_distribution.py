# Find and merge all Distribution LINE layers only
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
print(f"\nSearching for 'Distribution' LINE layers in groups...")
print("=" * 80)

# Find all Distribution layers that are LINES (geometry type 1)
distribution_layers = []

# Map of geometry types
geom_types = {0: 'Point', 1: 'LineString', 2: 'Polygon'}

def find_distribution_layers(node):
    for child in node.children():
        if isinstance(child, QgsLayerTreeGroup):
            find_distribution_layers(child)
        elif isinstance(child, QgsLayerTreeLayer):
            layer = child.layer()
            if layer and hasattr(layer, 'geometryType'):
                # Only line layers with "Distribution" in name
                # Exclude joint layers
                if (layer.geometryType() == 1 and 
                    'Distribution' in layer.name() and
                    'joint' not in layer.name().lower()):
                    distribution_layers.append(layer)
                    print(f"  [FOUND] {layer.name()} - {layer.featureCount()} features")

find_distribution_layers(project.layerTreeRoot())

print(f"\nTotal Distribution LINE layers found: {len(distribution_layers)}")

if len(distribution_layers) == 0:
    print("No Distribution line layers found!")
    qgs.exitQgis()
    sys.exit(1)

# Merge all Distribution layers
print(f"\nMerging {len(distribution_layers)} layers...")
result = processing.run("native:mergevectorlayers", {
    'LAYERS': distribution_layers,
    'CRS': None,
    'OUTPUT': 'memory:all_distribution'
})

merged = result['OUTPUT']
merged.setName('all Distribution')

# Add to project
project.addMapLayer(merged)

print(f"\n[OK] Merged layer created: '{merged.name()}' with {merged.featureCount()} features")

# Save project
success = project.write()
if success:
    print("[OK] Project saved successfully.")
else:
    print("[ERROR] Failed to save project.")

qgs.exitQgis()
