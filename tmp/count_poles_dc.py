# Auto-generated QGIS script
import sys
import os

# QGIS paths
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

import qgis
from qgis.core import *
import processing
from qgis.analysis import QgsNativeAlgorithms

# Initialize QGIS
qgs = QgsApplication([], False)
QgsApplication.setPrefixPath(qgis_home, True)
qgs.initQgis()

# Register processing algorithms
QgsApplication.processingRegistry().addProvider(QgsNativeAlgorithms())

# Load project
project_path = r'C:\VUMATEL drive\all sites QGIS\all zones  CRC35\New all zones s35\New all zones s35\all zones s35.qgz'
project = QgsProject.instance()
project.read(project_path)

print(f"Project loaded: {project.title() or project.fileName()}")
print(f"CRS: {project.crs().authid()}")

# Find layers
points_layers = project.mapLayersByName('all poles')
lines_layers = project.mapLayersByName('all DC')

if not points_layers:
    print("ERROR: Layer 'all poles' not found!")
    qgs.exitQgis()
    sys.exit(1)
if not lines_layers:
    print("ERROR: Layer 'all DC' not found!")
    qgs.exitQgis()
    sys.exit(1)

points = points_layers[0]
lines = lines_layers[0]

print(f"\nFound 'all poles': {points.featureCount()} features")
print(f"Found 'all DC': {lines.featureCount()} features")

# Method: Buffer lines by 5m, then count points inside buffer
print("\nBuffering 'all DC' by 5m...")
buffer_result = processing.run("native:buffer", {
    'INPUT': lines,
    'DISTANCE': 5.0,
    'SEGMENTS': 16,
    'END_CAP_STYLE': 0,
    'JOIN_STYLE': 0,
    'MITER_LIMIT': 2,
    'DISSOLVE': False,
    'OUTPUT': 'memory:buffered_dc'
})
buffered = buffer_result['OUTPUT']

print(f"Buffer created: {buffered.featureCount()} features")

# Count points inside buffer
points.removeSelection()
processing.run("native:selectbylocation", {
    'INPUT': points,
    'PREDICATE': [0],        # 0 = intersect
    'INTERSECT': buffered,
    'METHOD': 0               # new selection
})

count = points.selectedFeatureCount()
total = points.featureCount()
points.removeSelection()

print(f"\n=== RESULT ===")
print(f"{count}/{total} poles in 'all poles' are within 5m of 'all DC'")
print(f"({total - count} poles are NOT within 5m)")

# Cleanup
qgs.exitQgis()
