import sqlite3
import os
import re

base = r'C:\VUMATEL drive\all sites QGIS\all zones  CRC35\New all zones s35\New all zones s35'
gpkg_files = [f for f in os.listdir(base) if f.endswith('.gpkg')]

# Find all layers related to our trace
print("=== Searching for relevant layers ===")
for gpkg in sorted(gpkg_files):
    path = os.path.join(base, gpkg)
    try:
        conn = sqlite3.connect(path)
        cursor = conn.cursor()
        cursor.execute("SELECT table_name FROM gpkg_contents")
        tables = [r[0] for r in cursor.fetchall()]
        
        relevant = [t for t in tables if any(kw in t.lower() for kw in 
            ['premise', 'drop', 'distribution', 'feeder', 'pole', 'joint', 'core'])]
        if relevant:
            print(f"\n{gpkg}:")
            for t in relevant:
                print(f"  - {t}")
        conn.close()
    except Exception as e:
        pass

# Also check for the specific premise name
print("\n=== Searching for premise '3PP5+8PC' ===")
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
                name_col = None
                for c in cols:
                    if c.lower() in ['name', 'premise_id', 'id', 'name_1']:
                        name_col = c
                        break
                if name_col:
                    cursor.execute(f"SELECT {name_col} FROM '{t}' WHERE {name_col} LIKE ? LIMIT 5", ('%3PP5+8PC%',))
                    found = cursor.fetchall()
                    if found:
                        print(f"  FOUND in {gpkg} -> {t} -> column '{name_col}': {found}")
            except:
                pass
        conn.close()
    except:
        pass

# Search for feeder joint GMGZ2_FJ01_AG01
print("\n=== Searching for feeder joint 'GMGZ2_FJ01_AG01' ===")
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
                name_col = None
                for c in cols:
                    if c.lower() in ['name', 'id', 'name_1', 'fj_name']:
                        name_col = c
                        break
                if name_col:
                    cursor.execute(f"SELECT {name_col} FROM '{t}' WHERE {name_col} LIKE ? LIMIT 5", ('%GMGZ2_FJ01_AG01%',))
                    found = cursor.fetchall()
                    if found:
                        print(f"  FOUND in {gpkg} -> {t} -> column '{name_col}': {found}")
            except:
                pass
        conn.close()
    except:
        pass
