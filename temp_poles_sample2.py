import sqlite3
import re

path = r'C:\VUMATEL drive\all sites QGIS\all zones  CRC35\New all zones s35\New all zones s35\all poles.gpkg'
conn = sqlite3.connect(path)
cursor = conn.cursor()

# Count totals
total = cursor.execute('SELECT COUNT(*) FROM "all_poles"').fetchone()[0]
print(f"Total poles: {total}\n")

# Check name2 column samples
cursor.execute('SELECT Name, name2, description FROM "all_poles" LIMIT 10')
rows = cursor.fetchall()
print("Sample Name / name2 / description patterns:")
for name, name2, desc in rows:
    # Find height in description
    height_from_desc = None
    if desc:
        # Look for patterns like _6m, _7m, _9m in description
        m = re.search(r'_(\d+)m[<_]', desc)
        if m:
            height_from_desc = m.group(1) + 'm'
        # Also look for <td>6m</td> patterns
        m2 = re.search(r'<td>(\d+)m</td>', desc)
        if m2:
            height_from_desc = m2.group(1) + 'm'
    print(f"  Name: {name} | name2: {name2} | desc height: {height_from_desc}")

# Now let's look at a full description to understand HTML structure
cursor.execute('SELECT description FROM "all_poles" WHERE description LIKE "%6m%" LIMIT 1')
row = cursor.fetchone()
if row:
    print(f"\n\nFull description sample (6m pole):")
    print(row[0][:800])

conn.close()
