import sqlite3
import re
import os

base = r'C:\VUMATEL drive\all sites QGIS\all zones  CRC35\New all zones s35\New all zones s35'
gpkg_files = [f for f in os.listdir(base) if f.endswith('.gpkg')]

for gpkg in sorted(gpkg_files):
    path = os.path.join(base, gpkg)
    try:
        conn = sqlite3.connect(path)
        cursor = conn.cursor()
        cursor.execute("SELECT table_name FROM gpkg_contents")
        tables = [r[0] for r in cursor.fetchall()]
        
        pole_layers = [t for t in tables if 'pole' in t.lower()]
        if not pole_layers:
            conn.close()
            continue
        
        print(f"\n{gpkg}:")
        for layer_name in pole_layers:
            # Check columns
            cursor.execute(f'PRAGMA table_info("{layer_name}")')
            cols = [c[1] for c in cursor.fetchall()]
            
            if 'description' not in cols:
                print(f"  [{layer_name}] SKIP: no 'description' column")
                continue
            
            # Add icon column if not exists
            if 'icon' not in cols:
                cursor.execute(f'ALTER TABLE "{layer_name}" ADD COLUMN icon TEXT')
                conn.commit()
                print(f"  [{layer_name}] Added 'icon' column")
            else:
                print(f"  [{layer_name}] 'icon' column exists")
            
            # Get description and update icon
            cursor.execute(f'SELECT fid, description FROM "{layer_name}"')
            rows = cursor.fetchall()
            updated = 0
            
            for fid, desc in rows:
                icon_value = None
                if desc:
                    match = re.search(r'<td>\s*Description\s*</td>\s*<td>\s*([^<]+?)\s*</td>', desc, re.IGNORECASE | re.DOTALL)
                    if match:
                        icon_value = match.group(1).strip()
                
                cursor.execute(f'UPDATE "{layer_name}" SET icon = ? WHERE fid = ?', (icon_value, fid))
                updated += 1
            
            conn.commit()
            print(f"  [{layer_name}] Updated {updated} rows")
            
            # Verify
            cursor.execute(f'SELECT COUNT(*) FROM "{layer_name}" WHERE icon IS NOT NULL')
            icon_count = cursor.fetchone()[0]
            cursor.execute(f'SELECT COUNT(*) FROM "{layer_name}"')
            total_count = cursor.fetchone()[0]
            print(f"  [{layer_name}] icon populated: {icon_count}/{total_count}")
        
        conn.close()
    except Exception as e:
        print(f"{gpkg}: ERROR - {e}")
