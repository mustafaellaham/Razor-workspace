import sqlite3
import os

base = r'C:\VUMATEL drive\all sites QGIS\all zones  CRC35\New all zones s35\New all zones s35'
gpkg_files = [f for f in os.listdir(base) if f.endswith('.gpkg')]

# Broader search for "3PP5" and "GMGZ2"
print("=== Broad search for '3PP5' in all text columns ===")
for gpkg in sorted(gpkg_files):
    path = os.path.join(base, gpkg)
    try:
        conn = sqlite3.connect(path)
        cursor = conn.cursor()
        cursor.execute("SELECT table_name FROM gpkg_contents")
        tables = [r[0] for r in cursor.fetchall()]
        
        for t in tables:
            try:
                cursor.execute(f"PRAGMA table_info('{t}')")
                cols = [c[1] for c in cursor.fetchall()]
                for c in cols:
                    try:
                        cursor.execute(f"SELECT {c} FROM '{t}' WHERE CAST({c} AS TEXT) LIKE ? LIMIT 3", ('%3PP5%',))
                        found = cursor.fetchall()
                        if found:
                            print(f"  {gpkg} -> {t} -> {c}: {found}")
                    except:
                        pass
            except:
                pass
        conn.close()
    except:
        pass

print("\n=== Broad search for 'GMGZ2' in all text columns ===")
for gpkg in sorted(gpkg_files):
    path = os.path.join(base, gpkg)
    try:
        conn = sqlite3.connect(path)
        cursor = conn.cursor()
        cursor.execute("SELECT table_name FROM gpkg_contents")
        tables = [r[0] for r in cursor.fetchall()]
        
        for t in tables:
            try:
                cursor.execute(f"PRAGMA table_info('{t}')")
                cols = [c[1] for c in cursor.fetchall()]
                for c in cols:
                    try:
                        cursor.execute(f"SELECT {c} FROM '{t}' WHERE CAST({c} AS TEXT) LIKE ? LIMIT 5", ('%GMGZ2%',))
                        found = cursor.fetchall()
                        if found:
                            print(f"  {gpkg} -> {t} -> {c}: {found}")
                    except:
                        pass
            except:
                pass
        conn.close()
    except:
        pass

# Also search in merged files for the premise
print("\n=== Search in merged all files ===")
merged_files = ['all_Distribution_active.gpkg', 'all_Distribution_active2.gpkg', 
                'all_Distribution_joints_merged.gpkg', 'all_Distribution_merged.gpkg',
                'all poles.gpkg', 'all DC.gpkg', 'all DC with No poles passing.gpkg']
for gpkg in merged_files:
    path = os.path.join(base, gpkg)
    if not os.path.exists(path):
        continue
    try:
        conn = sqlite3.connect(path)
        cursor = conn.cursor()
        cursor.execute("SELECT table_name FROM gpkg_contents")
        tables = [r[0] for r in cursor.fetchall()]
        for t in tables:
            try:
                cursor.execute(f"PRAGMA table_info('{t}')")
                cols = [c[1] for c in cursor.fetchall()]
                for c in cols:
                    try:
                        cursor.execute(f"SELECT {c} FROM '{t}' WHERE CAST({c} AS TEXT) LIKE ? LIMIT 3", ('%3PP5%',))
                        found = cursor.fetchall()
                        if found:
                            print(f"  {gpkg} -> {t} -> {c}: {found}")
                    except:
                        pass
            except:
                pass
        conn.close()
    except:
        pass
