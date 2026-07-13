# Regenerate GeoPackage with correct internal layer name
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

print(f"Project loaded")
print(f"\nSearching for 'Distribution' LINE layers...")
print("=" * 80)

# Find all Distribution line layers (skip existing 'all Distribution' layers)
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
                    'joint' not in layer.name().lower() and
                    'all Distribution' not in layer.name()):
                    distribution_layers.append(layer)
                    print(f"  [FOUND] {layer.name()} - {layer.featureCount()} features")

find_distribution_layers(project.layerTreeRoot())

print(f"\nTotal: {len(distribution_layers)} layers")

if len(distribution_layers) == 0:
    print("No layers found!")
    qgs.exitQgis()
    sys.exit(1)

# Output path with _active suffix
output_path = r'C:\VUMATEL drive\all sites QGIS\all zones  CRC35\New all zones s35\New all zones s35\all_Distribution_active.gpkg'

# Remove existing file if exists
if os.path.exists(output_path):
    os.remove(output_path)
    print(f"Removed existing file.")

print(f"\nMerging to GeoPackage: {output_path}")

# Merge directly to GeoPackage
result = processing.run("native:mergevectorlayers", {
    'LAYERS': distribution_layers,
    'CRS': None,
    'OUTPUT': output_path
})

print(f"[OK] Created: {output_path}")

# Now rename the internal layer name inside the GeoPackage
# Load it, rename, and save
print(f"\nRenaming internal layer name to 'all_Distribution_active'...")

gpkg_layer = QgsVectorLayer(output_path, 'all_Distribution_active', 'ogr')
if gpkg_layer.isValid():
    print(f"[OK] Loaded with {gpkg_layer.featureCount()} features")
    
    # Export with correct name using ogr2ogr via processing
    # Save vector layer with new layer name
    options = QgsVectorFileWriter.SaveVectorOptions()
    options.driverName = 'GPKG'
    options.layerName = 'all_Distribution_active'
    options.actionOnExistingFile = QgsVectorFileWriter.CreateOrOverwriteFile
    
    # Write to temp first, then replace
    temp_path = output_path + '.tmp'
    
    error = QgsVectorFileWriter.writeAsVectorFormatV3(
        gpkg_layer,
        temp_path,
        QgsCoordinateTransformContext(),
        options
    )
    
    if error[0] == QgsVectorFileWriter.NoError:
        os.remove(output_path)
        os.rename(temp_path, output_path)
        print(f"[OK] Internal layer name set to 'all_Distribution_active'")
    else:
        print(f"[WARN] Could not rename internal layer, but file is usable.")
        if os.path.exists(temp_path):
            os.remove(temp_path)
else:
    print("[ERROR] Failed to load GeoPackage!")

# Verify
print(f"\nVerifying...")
verify = QgsVectorLayer(output_path, 'test', 'ogr')
if verify.isValid():
    print(f"[OK] File: {output_path}")
    print(f"[OK] Internal layer name: {verify.name()}")
    print(f"[OK] Features: {verify.featureCount()}")
    print(f"[OK] CRS: {verify.crs().authid()}")

qgs.exitQgis()
