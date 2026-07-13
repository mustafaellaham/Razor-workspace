import sqlite3
import re

path = r'C:\VUMATEL drive\all sites QGIS\all zones  CRC35\New all zones s35\New all zones s35\all poles.gpkg'
conn = sqlite3.connect(path)
cursor = conn.cursor()

# Check the desc column
print("=== Checking 'desc' column ===")
cursor.execute('SELECT Name, desc, description FROM "all_poles" LIMIT 10')
rows = cursor.fetchall()
for name, desc_col, desc_html in rows:
    print(f"Name: {name}")
    print(f"  desc column: {repr(desc_col)}")
    # Extract from HTML
    if desc_html:
        match = re.search(r'<td>\s*Description\s*</td>\s*<td>\s*([^<]+?)\s*</td>', desc_html, re.IGNORECASE | re.DOTALL)
        if match:
            print(f"  HTML Description: {repr(match.group(1).strip())}")
        else:
            # Try other patterns
            match2 = re.search(r'<td>\s*Length\s*</td>\s*<td>\s*(\d+)\s*</td>', desc_html, re.IGNORECASE | re.DOTALL)
            if match2:
                print(f"  HTML Length: {match2.group(1)}")
            else:
                print(f"  HTML snippet: {repr(desc_html[:100])}")
    print()

# Count how many have desc column populated vs not
cursor.execute('SELECT COUNT(*) FROM "all_poles" WHERE desc IS NOT NULL')
desc_count = cursor.fetchone()[0]
cursor.execute('SELECT COUNT(*) FROM "all_poles"')
total = cursor.fetchone()[0]
print(f"Total poles: {total}")
print(f"Poles with desc column: {desc_count}")
print(f"Poles without desc column: {total - desc_count}")

conn.close()
