import sqlite3
import re

conn = sqlite3.connect(r'C:\VUMATEL drive\all sites QGIS\all zones  CRC35\New all zones s35\New all zones s35\all_Distribution_joints_merged.gpkg')
cursor = conn.cursor()

table_name = '"all Distribution joints"'

# Count all rows first
cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
total = cursor.fetchone()[0]

# Get all rows with their Name and description
cursor.execute(f"SELECT Name, description FROM {table_name}")
rows = cursor.fetchall()

name_1_8 = 0
name_1_9 = 0
html_type_8 = 0
html_type_9 = 0
both_8 = 0
both_9 = 0
other = 0

for name, desc in rows:
    name_type = None
    html_type = None
    
    # Check name for _1:8 or _1:9
    if name and '_1:8' in name:
        name_type = 8
        name_1_8 += 1
    elif name and '_1:9' in name:
        name_type = 9
        name_1_9 += 1
    
    # Check HTML description for Type
    if desc:
        # Look for <td>Type</td> followed by <td>X</td> where X is 8 or 9
        match = re.search(r'<td>Type</td>\s*<td>(\d+)</td>', desc, re.IGNORECASE)
        if match:
            t = int(match.group(1))
            if t == 8:
                html_type_8 += 1
                html_type = 8
            elif t == 9:
                html_type_9 += 1
                html_type = 9
    
    if name_type == 8 and html_type == 8:
        both_8 += 1
    elif name_type == 9 and html_type == 9:
        both_9 += 1
    elif name_type is None and html_type is None:
        other += 1

print(f"Total rows: {total}")
print(f"")
print(f"By Name column (_1:8 / _1:9):")
print(f"  Type 1:8 (from name): {name_1_8}")
print(f"  Type 1:9 (from name): {name_1_9}")
print(f"")
print(f"By HTML description (Type field):")
print(f"  Type 8: {html_type_8}")
print(f"  Type 9: {html_type_9}")
print(f"")
print(f"Both agree (name + HTML):")
print(f"  Type 8: {both_8}")
print(f"  Type 9: {both_9}")
print(f"")
print(f"Other (no type found in either): {other}")
print(f"Sum check: {html_type_8 + html_type_9 + other} =? {total}")

conn.close()
