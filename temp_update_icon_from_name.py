import sqlite3
import re

# Path to the SpatiaLite extension
dll_path = r'C:\Program Files\QGIS 3.44.11\bin\mod_spatialite.dll'

gpkg_path = r'C:\VUMATEL drive\all sites QGIS\all zones  CRC35\New all zones s35\New all zones s35\all poles.gpkg'

conn = sqlite3.connect(gpkg_path)

# Enable loading extensions and load SpatiaLite
conn.enable_load_extension(True)
conn.load_extension(dll_path)
print("SpatiaLite loaded successfully")

cursor = conn.cursor()
layer_name = 'all_poles'

# Count how many rows have NULL icon
cursor.execute(f'SELECT COUNT(*) FROM "{layer_name}" WHERE icon IS NULL')
null_count = cursor.fetchone()[0]
print(f"Rows with NULL icon: {null_count}")

# Get all rows with NULL icon
cursor.execute(f'SELECT fid, Name FROM "{layer_name}" WHERE icon IS NULL')
rows = cursor.fetchall()

updated = 0
not_matched = 0
samples_not_matched = []

for fid, name in rows:
    if name:
        match = re.search(r'_(\d+)m$', name)
        if match:
            height = match.group(1)
            cursor.execute(f'UPDATE "{layer_name}" SET icon = ? WHERE fid = ?', (height, fid))
            updated += 1
        else:
            not_matched += 1
            if len(samples_not_matched) < 5:
                samples_not_matched.append(name)
    else:
        not_matched += 1
        if len(samples_not_matched) < 5:
            samples_not_matched.append("(NULL name)")

conn.commit()

print(f"Updated {updated} rows")
print(f"Not matched: {not_matched}")
if samples_not_matched:
    print(f"Sample names that didn't match pattern: {samples_not_matched}")

# Verify
cursor.execute(f'SELECT COUNT(*) FROM "{layer_name}" WHERE icon IS NULL')
remaining_null = cursor.fetchone()[0]
print(f"Remaining NULL icons: {remaining_null}")

# Show some results
cursor.execute(f'SELECT Name, icon FROM "{layer_name}" WHERE icon IS NOT NULL LIMIT 5')
for row in cursor.fetchall():
    print(f"  {row[0]} -> icon={row[1]}")

conn.close()
print("Done.")
