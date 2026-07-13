import sqlite3
import os

base = r'C:\VUMATEL drive\all sites QGIS\all zones  CRC35\New all zones s35\New all zones s35'
gpkg_files = sorted([f for f in os.listdir(base) if f.endswith('.gpkg')])

print("=" * 80)
print("ALL LAYERS ACROSS ALL GPKG FILES")
print("=" * 80)

for gpkg in gpkg_files:
    path = os.path.join(base, gpkg)
    try:
        conn = sqlite3.connect(path)
        cursor = conn.cursor()
        cursor.execute("SELECT table_name, data_type FROM gpkg_contents ORDER BY table_name")
        rows = cursor.fetchall()
        conn.close()
        
        print(f"\n{gpkg}")
        print("-" * 60)
        for table_name, data_type in rows:
            geom_icon = "📍" if data_type == "features" else "📄"
            print(f"  {geom_icon} {table_name}")
    except Exception as e:
        print(f"\n{gpkg}")
        print(f"  [ERROR: {e}]")

print(f"\n{'=' * 80}")
print(f"Total .gpkg files: {len(gpkg_files)}")
