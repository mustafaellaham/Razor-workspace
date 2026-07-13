import sqlite3
import os

# List all gpkg files
base = r'C:\VUMATEL drive\all sites QGIS\all zones  CRC35\New all zones s35\New all zones s35'
gpkg_files = [f for f in os.listdir(base) if f.endswith('.gpkg')]

for gpkg in sorted(gpkg_files):
    path = os.path.join(base, gpkg)
    try:
        conn = sqlite3.connect(path)
        cursor = conn.cursor()
        cursor.execute("SELECT table_name FROM gpkg_contents")
        tables = [r[0] for r in cursor.fetchall()]
        conn.close()
        # Filter tables containing MH or core (case insensitive)
        mh_tables = [t for t in tables if 'mh' in t.lower() or 'core' in t.lower() or 'manhole' in t.lower()]
        if mh_tables:
            print(f"\n{gpkg}:")
            for t in mh_tables:
                print(f"  - {t}")
    except Exception as e:
        pass
