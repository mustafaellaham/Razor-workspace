# -*- coding: utf-8 -*-
"""
QGIS Field Calculator Script
Finds all layers named 'pole' (or containing 'pole'), 
adds an 'icon' field, and populates it with the result of:
    regexp_substr("description", '<td>Description</td>\\s*<td>([^<]+)</td>')

How to run:
1. Open QGIS
2. Plugins → Python Console (or Ctrl+Alt+P)
3. Paste this entire script and press Enter
"""

from qgis.core import QgsProject, QgsExpression, QgsExpressionContext, QgsExpressionContextUtils, QgsField
from PyQt5.QtCore import QVariant

project = QgsProject.instance()
layers = project.mapLayers().values()

expr_text = "regexp_substr(\"description\", '<td>Description</td>\\\\s*<td>([^<]+)</td>')"
expression = QgsExpression(expr_text)

# Prepare the expression (check for errors)
if expression.hasParserError():
    print(f"[ERROR] Expression parse error: {expression.parserErrorString()}")
else:
    print(f"[OK] Expression parsed: {expr_text}")

found_any = False

for layer in layers:
    layer_name = layer.name()
    if "pole" in layer_name.lower():
        found_any = True
        print(f"\n[PROCESSING] Layer: '{layer_name}' (id: {layer.id()})")
        
        # Check if 'description' field exists
        field_names = [f.name() for f in layer.fields()]
        if "description" not in field_names:
            print(f"  [SKIP] No 'description' field found. Fields: {field_names}")
            continue
        
        # Check if 'icon' field exists, add if not
        if "icon" not in field_names:
            layer.startEditing()
            field = QgsField("icon", QVariant.String, len=255)
            if layer.addAttribute(field):
                print(f"  [OK] Added 'icon' field")
            else:
                print(f"  [WARN] Could not add 'icon' field")
            layer.commitChanges()
        else:
            print(f"  [INFO] 'icon' field already exists")
        
        # Update features with the expression
        layer.startEditing()
        
        context = QgsExpressionContext()
        context.appendScopes(QgsExpressionContextUtils.globalProjectLayerScopes(layer))
        
        updated = 0
        for feature in layer.getFeatures():
            context.setFeature(feature)
            result = expression.evaluate(context)
            
            # Handle NULL/None results
            if result is None or result == QVariant():
                result = ""
            else:
                result = str(result)
            
            feature_id = feature.id()
            icon_idx = layer.fields().indexOf("icon")
            layer.changeAttributeValue(feature_id, icon_idx, result)
            updated += 1
        
        if layer.commitChanges():
            print(f"  [OK] Updated {updated} features")
        else:
            print(f"  [WARN] Commit changes returned False. Check layer editing state.")

if not found_any:
    print("[WARN] No layers with 'pole' in the name were found.")
    print("Available layers:")
    for layer in layers:
        print(f"  - {layer.name()}")
else:
    print("\n[COMPLETE] Done processing all 'pole' layers.")
    print("If changes were committed successfully, the 'icon' column is now populated.")
    print("If not, save your project to persist changes.")
