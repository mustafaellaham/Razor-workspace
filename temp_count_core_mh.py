import sqlite3

# Check the Core Manhole layer in MGR_Z01
path = r'C:\VUMATEL drive\all sites QGIS\all zones  CRC35\New all zones s35\New all zones s35\VR_HHS_MGR_Z01_(MEGORING)_Rev0.04.gpkg'
conn = sqlite3.connect(path)
cursor = conn.cursor()

table_name = '"Core Manhole"'

cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
count = cursor.fetchone()[0]

# Check geometry type
cursor.execute(f"SELECT geom FROM {table_name} LIMIT 1")
row = cursor.fetchone()
print(f"Core Manhole points: {count}")
if row and row[0]:
    # First few bytes of geometry might indicate type
    geom = row[0]
    print(f"First geom bytes: {geom[:20]}")

conn.close()

# Also search all gpkg files for any layer that might match "core MHs"
import os
base = r'C:\VUMATEL drive\all sites QGIS\all zones  CRC35\New all zones s35\New all zones s35'
print("\n--- All layers containing 'core' in any gpkg ---")
for gpkg in sorted(os.listdir(base)):
    if not gpkg.endswith('.gpkg'):
        continue
    p = os.path.join(base, gpkg)
    try:
        c = sqlite3.connect(p)
        cur = c.cursor()
        cur.execute("SELECT table_name FROM gpkg_contents")
        for row in cur.fetchall():
            t = row[0]
            if 'core' in t.lower():
                cur.execute(f"SELECT COUNT(*) FROM \"{t}\"")
                cnt = cur.fetchone()[0]
                print(f"  {gpkg} | {t} | {cnt} features")
        c.close()
    except:
        pass
