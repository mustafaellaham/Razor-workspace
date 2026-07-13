import sqlite3
import os

# Check merged/all files for any manhole or MH layers
base = r'C:\VUMATEL drive\all sites QGIS\all zones  CRC35\New all zones s35\New all zones s35'
merged_files = ['all DC.gpkg', 'all DC with No poles passing.gpkg', 'all poles.gpkg', 
                'all_Distribution_active.gpkg', 'all_Distribution_active2.gpkg',
                'all_Distribution_joints_merged.gpkg', 'all_Distribution_merged.gpkg']

print("--- Checking merged files for MH/Manhole layers ---")
for gpkg in merged_files:
    p = os.path.join(base, gpkg)
    if not os.path.exists(p):
        continue
    try:
        c = sqlite3.connect(p)
        cur = c.cursor()
        cur.execute("SELECT table_name FROM gpkg_contents")
        tables = [r[0] for r in cur.fetchall()]
        mh_tables = [t for t in tables if 'mh' in t.lower() or 'manhole' in t.lower()]
        if mh_tables:
            print(f"\n{gpkg}:")
            for t in mh_tables:
                cur.execute(f"SELECT COUNT(*) FROM \"{t}\"")
                cnt = cur.fetchone()[0]
                print(f"  {t}: {cnt}")
        c.close()
    except Exception as e:
        print(f"Error in {gpkg}: {e}")

# Also check all individual files for any table with 'manhole' or 'mh' 
print("\n--- All individual site files with MH/Manhole layers ---")
for gpkg in sorted(os.listdir(base)):
    if not gpkg.endswith('.gpkg') or gpkg in merged_files:
        continue
    p = os.path.join(base, gpkg)
    try:
        c = sqlite3.connect(p)
        cur = c.cursor()
        cur.execute("SELECT table_name FROM gpkg_contents")
        tables = [r[0] for r in cur.fetchall()]
        mh_tables = [t for t in tables if 'mh' in t.lower() or 'manhole' in t.lower()]
        if mh_tables:
            print(f"\n{gpkg}:")
            for t in mh_tables:
                cur.execute(f"SELECT COUNT(*) FROM \"{t}\"")
                cnt = cur.fetchone()[0]
                print(f"  {t}: {cnt}")
        c.close()
    except:
        pass
