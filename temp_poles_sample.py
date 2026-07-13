import sqlite3
import re

path = r'C:\VUMATEL drive\all sites QGIS\all zones  CRC35\New all zones s35\New all zones s35\all poles.gpkg'
conn = sqlite3.connect(path)
cursor = conn.cursor()

# Check columns
cursor.execute('PRAGMA table_info("all_poles")')
columns = [col[1] for col in cursor.fetchall()]
print(f"Columns: {columns}")

# Get sample rows to understand naming patterns
cursor.execute('SELECT Name, description FROM "all_poles" LIMIT 5')
rows = cursor.fetchall()
print("\nSample rows:")
for i, (name, desc) in enumerate(rows, 1):
    print(f"  {i}. Name: {name}")
    # Extract a snippet from description around pole height if present
    if desc and ('6m' in desc or '7m' in desc or '9m' in desc):
        idx = desc.find('m<')
        snippet = desc[max(0, idx-20):idx+20] if idx >= 0 else "N/A"
        print(f"     Desc snippet: ...{snippet}...")
    print()

conn.close()
