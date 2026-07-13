import sqlite3
import re

path = r'C:\VUMATEL drive\all sites QGIS\all zones  CRC35\New all zones s35\New all zones s35\all poles.gpkg'
conn = sqlite3.connect(path)
cursor = conn.cursor()

# Find rows where the Description pattern didn't match
cursor.execute('SELECT Name, description FROM "all_poles"')
rows = cursor.fetchall()

no_match = []
for name, desc in rows:
    if desc:
        match = re.search(r'<td>\s*Description\s*</td>\s*<td>\s*([^<]+?)\s*</td>', desc, re.IGNORECASE | re.DOTALL)
        if not match:
            no_match.append((name, desc))

print(f"Total rows with desc but no Description match: {len(no_match)}")
print(f"\n--- Sample 5 HTML structures ---")
for i, (name, desc) in enumerate(no_match[:5], 1):
    print(f"\n{i}. Name: {name}")
    print(f"HTML length: {len(desc)}")
    # Find all <td>...</td> pairs
    tds = re.findall(r'<td>([^<]*?)</td>\s*<td>([^<]*?)</td>', desc, re.DOTALL)
    print("  Key-value pairs:")
    for k, v in tds[:10]:
        k_clean = k.strip()
        v_clean = v.strip()
        if k_clean or v_clean:
            print(f"    '{k_clean}' -> '{v_clean}'")

conn.close()
