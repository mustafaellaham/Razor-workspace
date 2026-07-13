import sqlite3
import re

conn = sqlite3.connect(r'C:\VUMATEL drive\all sites QGIS\all zones  CRC35\New all zones s35\New all zones s35\all_Distribution_joints_merged.gpkg')
cursor = conn.cursor()

table_name = '"all Distribution joints"'

cursor.execute(f"SELECT Name, description FROM {table_name}")
rows = cursor.fetchall()

# Debug: check rows where no type was found
no_type_found = []
for name, desc in rows:
    name_type = None
    html_type = None
    
    if name and '_1:8' in name:
        name_type = 8
    elif name and '_1:9' in name:
        name_type = 9
    
    if desc:
        match = re.search(r'<td>Type</td>\s*<td>(\d+)</td>', desc, re.IGNORECASE)
        if match:
            html_type = int(match.group(1))
    
    if name_type is None and html_type is None:
        # extract a snippet around "Type" if present
        if desc and 'Type' in desc:
            # find the index and extract surrounding context
            idx = desc.find('Type')
            snippet = desc[max(0, idx-50):idx+100]
            no_type_found.append((name, snippet))
        else:
            no_type_found.append((name, "NO HTML or no Type keyword"))
    
    if len(no_type_found) >= 10:
        break

print("First 10 rows where no type was found:")
for i, (name, snippet) in enumerate(no_type_found, 1):
    print(f"{i}. Name: {name}")
    print(f"   Snippet: {snippet}")
    print()

# Also check for alternative HTML patterns
print("Checking alternative patterns...")
cursor.execute(f"SELECT description FROM {table_name}")
all_desc = [r[0] for r in cursor.fetchall() if r[0]]

patterns = [
    r'<td>Type</td>\s*<td>(\d+)</td>',
    r'<td[^>]*>Type</td>\s*<td[^>]*>(\d+)</td>',
    r'Type</td>\s*<td>(\d+)</td>',
    r'Type</td>\s*<td>\s*(\d+)\s*</td>',
]

for pat in patterns:
    count = sum(1 for d in all_desc if re.search(pat, d, re.IGNORECASE))
    print(f"Pattern '{pat}': {count} matches")

conn.close()
