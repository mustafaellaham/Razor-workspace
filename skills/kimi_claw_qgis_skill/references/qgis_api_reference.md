# PyQGIS Complete API Reference
## Read this when generating code for QGIS operations

---

## CORE CLASSES (Always Available)

### QgsProject — The Project
```python
project = QgsProject.instance()  # Get current project
project.title()                  # Project title
project.crs().authid()          # CRS (e.g., 'EPSG:32735')
project.mapLayers()              # Dict of all layers {id: layer}
project.mapLayersByName('name')  # List of layers matching name
project.addMapLayer(layer)       # Add layer to project
project.removeMapLayer(layer.id())  # Remove layer
project.fileName()               # Project file path
```

### QgsVectorLayer — Vector Data
```python
layer = QgsVectorLayer(path, name, 'ogr')  # Load from file
layer = iface.addVectorLayer(path, name, 'ogr')  # Load and add to project
layer.name()                     # Layer name
layer.featureCount()             # Number of features
layer.fields()                   # QgsFields object
layer.fields().names()           # List of field names
layer.fields().indexOf('name')   # Get field index
layer.crs().authid()            # Layer CRS
layer.geometryType()            # 0=Point, 1=LineString, 2=Polygon
layer.wkbType()                 # Exact geometry type
layer.source()                  # Data source path
layer.isValid()                 # True if layer loaded correctly

# Editing
layer.startEditing()
layer.addAttribute(QgsField('new_col', QVariant.String, len=50))
layer.deleteAttribute(index)
layer.changeAttributeValue(feature_id, field_index, new_value)
layer.commitChanges()           # Save changes
layer.rollBack()                # Discard changes

# Selection
layer.removeSelection()
layer.selectByIds([id1, id2])
layer.selectedFeatureCount()
layer.selectedFeatures()        # Generator of selected QgsFeature

# Iteration
for feature in layer.getFeatures():
    pass
for feature in layer.getFeatures(QgsFeatureRequest().setLimit(10)):
    pass

# Filtering
expr = QgsExpression("field = 'value'")
request = QgsFeatureRequest(expr)
for feature in layer.getFeatures(request):
    pass
```

### QgsFeature — Single Feature
```python
feature.id()                     # Feature ID
feature.geometry()              # QgsGeometry
feature['field_name']           # Get attribute value
feature.attributes()            # List of all values
feature.setAttribute(index, value)
```

### QgsGeometry — Geometry Operations
```python
geom = feature.geometry()
geom.isNull()                   # True if empty
geom.isEmpty()                  # True if empty
geom.isGeosValid()             # True if valid geometry
geom.isMultipart()             # True if multipart
geom.type()                     # 0=Point, 1=Line, 2=Polygon
geom.wkbType()                  # Detailed type
geom.centroid()                 # Centroid as QgsGeometry
geom.buffer(distance, segments) # Buffer
geom.area()                     # Area
geom.length()                   # Length
geom.distance(other_geom)       # Distance to other geometry
geom.intersects(other)          # True if intersects
geom.contains(other)            # True if contains
geom.within(other)              # True if within
geom.touches(other)             # True if touches
geom.crosses(other)             # True if crosses
geom.overlaps(other)            # True if overlaps
geom.disjoint(other)            # True if disjoint
geom.equals(other)              # True if equal
geom.asPoint()                  # QgsPointXY (for points)
geom.asPolyline()               # List of QgsPointXY (for lines)
geom.asPolygon()                # List of rings (for polygons)
geom.asWkt()                    # Well-Known Text string

# Construction
QgsGeometry.fromPointXY(QgsPointXY(x, y))
QgsGeometry.fromPolylineXY([QgsPointXY(x1,y1), QgsPointXY(x2,y2)])
```

### QgsPointXY — 2D Point
```python
pt = QgsPointXY(10.5, 20.3)
pt.x()                          # X coordinate
pt.y()                          # Y coordinate
pt.distance(other_point)        # Distance
```

### QgsField — Field Definition
```python
QgsField('name', QVariant.String, len=50)
QgsField('count', QVariant.Int)
QgsField('length', QVariant.Double, len=10, prec=2)
QgsField('date', QVariant.Date)
```

### QVariant Types
```python
QVariant.String     # Text
QVariant.Int        # Whole number
QVariant.Double     # Decimal number
QVariant.Bool       # True/False
QVariant.Date       # Date
QVariant.DateTime   # Date+Time
```

---

## PROCESSING ALGORITHMS (Use These for Spatial Operations)

### Select by Location
```python
processing.run("native:selectbylocation", {
    'INPUT': point_layer,           # Layer to select FROM
    'PREDICATE': [0],              # [0]=intersect, [6]=within, [10]=within_distance
    'INTERSECT': other_layer,       # Layer to check against
    'DISTANCE': 5.0,               # Required when PREDICATE=[10]
    'METHOD': 0                     # 0=new, 1=add, 2=remove, 3=intersect
})
count = point_layer.selectedFeatureCount()
point_layer.removeSelection()
```

### Buffer
```python
processing.run("native:buffer", {
    'INPUT': layer,
    'DISTANCE': 50.0,              # Buffer distance in CRS units
    'SEGMENTS': 16,                # Segments for quarter circle
    'END_CAP_STYLE': 0,            # 0=round, 1=flat, 2=square
    'JOIN_STYLE': 0,               # 0=round, 1=miter, 2=bevel
    'MITER_LIMIT': 2,
    'DISSOLVE': False,             # True to dissolve overlapping buffers
    'OUTPUT': 'memory:buffered'
})
```

### Join Attributes by Location (Spatial Join)
```python
processing.run("native:joinattributesbylocation", {
    'INPUT': target_layer,
    'JOIN': join_layer,
    'PREDICATE': [0],              # [0]=intersect
    'JOIN_FIELDS': ['field1', 'field2'],  # Empty list = all fields
    'METHOD': 0,                   # 0=one-to-one, 1=one-to-many
    'DISCARD_NONMATCHING': False,
    'PREFIX': 'joined_',
    'OUTPUT': 'memory:joined'
})
```

### Join Attributes by Key (Non-Spatial)
```python
processing.run("native:joinattributestable", {
    'INPUT': target_layer,
    'FIELD': 'target_key_column',
    'INPUT_2': source_layer,
    'FIELD_2': 'source_key_column',
    'FIELDS_TO_COPY': ['field1', 'field2'],
    'METHOD': 1,                   # 0=keep_all, 1=keep_matching
    'DISCARD_NONMATCHING': False,
    'PREFIX': '',
    'OUTPUT': 'memory:joined'
})
```

### Join by Nearest
```python
processing.run("native:joinbynearest", {
    'INPUT': from_layer,
    'INPUT_2': to_layer,
    'FIELDS_TO_COPY': ['id_field'],
    'DISCARD_NONMATCHING': False,
    'PREFIX': 'nearest_',
    'NEIGHBORS': 1,                # Number of nearest to find
    'MAX_DISTANCE': 50.0,
    'OUTPUT': 'memory:joined'
})
```

### Count Points in Polygon
```python
processing.run("native:countpointsinpolygon", {
    'POLYGONS': polygon_layer,
    'POINTS': point_layer,
    'WEIGHT': None,
    'CLASSFIELD': None,
    'FIELD': 'NUMPOINTS',          # Output field name
    'OUTPUT': 'memory:counted'
})
```

### Field Calculator
```python
processing.run("native:fieldcalculator", {
    'INPUT': layer,
    'FIELD_NAME': 'new_field',
    'FIELD_TYPE': 0,               # 0=string, 1=int, 2=float
    'FIELD_LENGTH': 50,
    'FIELD_PRECISION': 0,
    'FORMULA': '$length',          # QgsExpression formula
    'OUTPUT': 'memory:calculated'
})
```

### Extract Vertices (Start/End Points)
```python
# Start points only
processing.run("native:extractvertices", {
    'INPUT': line_layer,
    'VERTICES': '0',               # '0'=first, '-1'=last, '0,-1'=both
    'OUTPUT': 'memory:start_points'
})
```

### Snap Geometries
```python
processing.run("native:snapgeometries", {
    'INPUT': point_layer,
    'REFERENCE_LAYER': line_layer,
    'TOLERANCE': 10.0,
    'BEHAVIOR': 0,                 # 0=prefer_aligning_nodes_insert
    'OUTPUT': 'memory:snapped'
})
```

### Check Validity
```python
processing.run("native:checkvalidity", {
    'INPUT_LAYER': layer,
    'METHOD': 2,                   # 2=GEOS method
    'IGNORE_RING_SELF_INTERSECTION': False,
    'VALID_OUTPUT': 'memory:valid',
    'INVALID_OUTPUT': 'memory:invalid',
    'ERROR_OUTPUT': 'memory:errors'
})
```

### Fix Geometries
```python
processing.run("native:fixgeometries", {
    'INPUT': layer,
    'OUTPUT': 'memory:fixed'
})
```

### Dissolve
```python
processing.run("native:dissolve", {
    'INPUT': layer,
    'FIELD': ['zone_id'],          # Fields to dissolve by
    'OUTPUT': 'memory:dissolved'
})
```

### Reproject Layer
```python
processing.run("native:reprojectlayer", {
    'INPUT': layer,
    'TARGET_CRS': 'EPSG:32735',
    'OUTPUT': 'memory:reprojected'
})
```

### Merge Vector Layers
```python
processing.run("native:mergevectorlayers", {
    'LAYERS': [layer1, layer2, layer3],
    'CRS': None,
    'OUTPUT': 'memory:merged'
})
```

### Save Selected Features
```python
processing.run("native:saveselectedfeatures", {
    'INPUT': layer,
    'OUTPUT': 'memory:selected'
})
```

### Delete Column
```python
processing.run("native:deletecolumn", {
    'INPUT': layer,
    'COLUMN': ['field1', 'field2'],
    'OUTPUT': 'memory:cleaned'
})
```

### Intersection
```python
processing.run("native:intersection", {
    'INPUT': layer_a,
    'OVERLAY': layer_b,
    'INPUT_FIELDS': [],
    'OVERLAY_FIELDS': [],
    'OUTPUT': 'memory:intersection'
})
```

---

## STYLING

### Fill (Polygons)
```python
symbol = QgsFillSymbol.createSimple({
    'color': '#90EE90',           # Fill color
    'outline_color': '#4CAF50',   # Border color
    'outline_width': '0.8'        # Border width
})
symbol.setOpacity(0.35)           # 35% opacity
layer.renderer().setSymbol(symbol)
layer.triggerRepaint()
```

### Line
```python
symbol = QgsLineSymbol.createSimple({
    'color': '#FFD700',
    'width': '2',
    'line_style': 'solid'         # solid, dash, dot, dash dot
})
layer.renderer().setSymbol(symbol)
layer.triggerRepaint()
```

### Marker (Points)
```python
symbol = QgsMarkerSymbol.createSimple({
    'name': 'circle',             # circle, square, triangle, diamond, star, cross
    'color': '#2196F3',
    'size': '4',
    'outline_color': 'black',
    'outline_width': '0.5'
})
layer.renderer().setSymbol(symbol)
layer.triggerRepaint()
```

### Named Color Reference
```python
colors = {
    'green_zone': '#90EE90',      # Coverage zones
    'yellow_line': '#FFD700',     # Fiber routes
    'splitter_yellow': '#FFEB3B', # Splitters
    'brown_pole': '#8B4513',      # Poles
    'blue_demand': '#2196F3',     # Demand points
    'red_co': '#FF0000',          # Central office
    'white': 'white',
    'black': 'black',
    'red': 'red',
    'green': 'green',
    'blue': 'blue',
}
```

---

## EXPRESSIONS (for Field Calculator and Filtering)

```python
$length                         # Geometry length
$area                           # Geometry area
$id                             # Feature ID
$geometry                       # Geometry WKT
"field_name"                    # Field value
concat("field1", '-', "field2") # Concatenate
substr("name", 1, 3)           # Substring
regexp_match("text", 'pattern') # Regex match
regexp_replace("text", 'old', 'new')  # Regex replace
upper("text") / lower("text")   # Case conversion
format_number("length", 2)      # Format number
if("cond", "true_val", "false_val")  # Conditional
```

---

## CRITICAL RULES (NEVER BREAK)

1. **ALWAYS use `processing.run()` for spatial operations** — NEVER invent methods like `layer.selectByLocation()`
2. **ALWAYS use `import processing`** as standalone — NEVER `from qgis.core import processing`
3. **ALWAYS use `createSimple()` for styling** — NEVER use `QgsSimpleFillSymbolLayer()` directly
4. **ALWAYS call `layer.triggerRepaint()` after styling changes**
5. **ALWAYS validate layer exists** using `QgsProject.instance().mapLayersByName()` before use
6. **ALWAYS use try/except around edits** and print clear error messages
7. **PREDICATE [10] requires DISTANCE parameter** — always include it for within-distance operations
