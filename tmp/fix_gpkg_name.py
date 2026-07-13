# Simple approach: use merge + save vector to set layer name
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

distribution_layers = []
for child in project.layerTreeRoot().findLayers():
    layer = child.layer()
    if layer and hasattr(layer, 'geometryType'):
        if (layer.geometryType() == 1 and 
            'Distribution' in layer.name() and
            'joint' not in layer.name().lower() and
            'all Distribution' not in layer.name()):
            distribution_layers.append(layer)

print(f"Found {len(distribution_layers)} layers to merge")

# Merge to memory first
result = processing.run("native:mergevectorlayers", {
    'LAYERS': distribution_layers,
    'CRS': None,
    'OUTPUT': 'memory:merged'
})

merged = result['OUTPUT']
print(f"Merged: {merged.featureCount()} features")

# Save with correct layer name
output_path = r'C:\VUMATEL drive\all sites QGIS\all zones  CRC35\New all zones s35\New all zones s35\all_Distribution_active2.gpkg'

options = QgsVectorFileWriter.SaveVectorOptions()
options.driverName = 'GPKG'
options.layerName = 'all_Distribution_active'
options.actionOnExistingFile = QgsVectorFileWriter.CreateOrOverwriteFile

error = QgsVectorFileWriter.writeAsVectorFormatV3(
    merged,
    output_path,
    QgsCoordinateTransformContext(),
    options
)

if error[0] == QgsVectorFileWriter.NoError:
    print(f"[OK] Saved: {output_path}")
    print(f"[OK] Internal layer name: 'all_Distribution_active'")
    
    # Verify
    verify = QgsVectorLayer(output_path + '|layername=all_Distribution_active', 'test', 'ogr')
    if verify.isValid():
        print(f"[OK] Verified: {verify.featureCount()} features")
    else:
        # Try without layername specifier
        verify2 = QgsVectorLayer(output_path, 'test', 'ogr')
        print(f"[OK] Layers in file: {verify2.dataProvider().subLayerNames()}")
else:
    print(f"[ERROR] {error}")

qgs.exitQgis()
