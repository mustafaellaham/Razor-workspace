import sqlite3
import os

base = r'C:\VUMATEL drive\all sites QGIS\all zones  CRC35\New all zones s35\New all zones s35'

# Check if there's a merged "all drops" file
for gpkg in os.listdir(base):
    if not gpkg.endswith('.gpkg'):
        continue
    path = os.path.join(base, gpkg)
    try:
        conn = sqlite3.connect(path)
        cursor = conn.cursor()
        cursor.execute("SELECT table_name FROM gpkg_contents")
        tables = [r[0] for r in cursor.fetchall()]
        drop_tables = [t for t in tables if 'drop' in t.lower()]
        if drop_tables:
            print(f"{gpkg}: {drop_tables}")
        conn.close()
    except:
        pass

# Also check the Ga-Magowa Zone 2 file for premise count and block info
path = os.path.join(base, 'Ga-Magowa Zone 2 HLD_REV.0.5.gpkg')
conn = sqlite3.connect(path)
cursor = conn.cursor()

cursor.execute("SELECT COUNT(*) FROM 'Premise data'")
print(f"\nZone 2 total premises: {cursor.fetchone()[0]}")

cursor.execute("SELECT COUNT(*) FROM 'Drops'")
print(f"Zone 2 total drops: {cursor.fetchone()[0]}")

cursor.execute("SELECT COUNT(*) FROM 'Distribution'")
print(f"Zone 2 total distribution cables: {cursor.fetchone()[0]}")

cursor.execute("SELECT COUNT(*) FROM 'Distribution_joints'")
print(f"Zone 2 total DJs: {cursor.fetchone()[0]}")

cursor.execute("SELECT COUNT(*) FROM 'Feeder Aggregation'")
print(f"Zone 2 total FJs: {cursor.fetchone()[0]}")

# Check if Drops have names other than "Drop cable"
cursor.execute("SELECT DISTINCT Name FROM 'Drops' LIMIT 10")
print(f"\nDrops names: {[r[0] for r in cursor.fetchall()]}")

# Check Distribution cable names
cursor.execute("SELECT Name FROM 'Distribution' LIMIT 5")
print(f"Distribution names (sample): {[r[0] for r in cursor.fetchall()]}")

# Check Feeder names
cursor.execute("SELECT Name FROM 'Feeder' LIMIT 5")
print(f"Feeder names (sample): {[r[0] for r in cursor.fetchall()]}")

conn.close()
