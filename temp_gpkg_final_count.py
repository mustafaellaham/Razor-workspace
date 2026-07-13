import sqlite3
import re

conn = sqlite3.connect(r'C:\VUMATEL drive\all sites QGIS\all zones  CRC35\New all zones s35\New all zones s35\all_Distribution_joints_merged.gpkg')
cursor = conn.cursor()

table_name = '"all Distribution joints"'

cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
total = cursor.fetchone()[0]

cursor.execute(f"SELECT Name, description FROM {table_name}")
rows = cursor.fetchall()

count_8 = 0
count_9 = 0
count_both = 0
count_neither = 0
count_ambiguous = 0

for name, desc in rows:
    name_type = None
    html_type = None
    
    if name:
        if '_1:8' in name:
            name_type = 8
        elif '_1:9' in name:
            name_type = 9
    
    if desc:
        match = re.search(r'<td>\s*Type\s*</td>\s*<td>\s*(\d+)\s*</td>', desc, re.IGNORECASE)
        if match:
            html_type = int(match.group(1))
    
    if name_type == 8 and html_type == 8:
        count_8 += 1
    elif name_type == 9 and html_type == 9:
        count_9 += 1
    elif name_type == 8 and html_type is None:
        count_8 += 1
    elif name_type == 9 and html_type is None:
        count_9 += 1
    elif name_type is None and html_type == 8:
        count_8 += 1
    elif name_type is None and html_type == 9:
        count_9 += 1
    elif name_type is None and html_type is None:
        count_neither += 1
    else:
        # Mismatch or ambiguous
        count_ambiguous += 1

print(f"Total rows in table: {total}")
print(f"Type 1:8 / Type 8: {count_8}")
print(f"Type 1:9 / Type 9: {count_9}")
print(f"Unknown (no type info): {count_neither}")
print(f"Ambiguous (name and HTML disagree): {count_ambiguous}")
print(f"Sum check: {count_8 + count_9 + count_neither + count_ambiguous} = {total}")

conn.close()
