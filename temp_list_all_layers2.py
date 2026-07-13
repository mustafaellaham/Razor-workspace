import sqlite3
import os

base = r'C:\VUMATEL drive\all sites QGIS\all zones  CRC35\New all zones s35\New all zones s35'
gpkg_files = sorted([f for f in os.listdir(base) if f.endswith('.gpkg')])

output_lines = []
output_lines.append("=" * 80)
output_lines.append("ALL LAYERS ACROSS ALL GPKG FILES")
output_lines.append("=" * 80)

total_layers = 0

for gpkg in gpkg_files:
    path = os.path.join(base, gpkg)
    try:
        conn = sqlite3.connect(path)
        cursor = conn.cursor()
        cursor.execute("SELECT table_name, data_type FROM gpkg_contents ORDER BY table_name")
        rows = cursor.fetchall()
        conn.close()
        
        output_lines.append(f"\n{gpkg}")
        output_lines.append("-" * 60)
        for table_name, data_type in rows:
            marker = "[VECTOR]" if data_type == "features" else f"[{data_type.upper()}]"
            output_lines.append(f"  {marker} {table_name}")
            total_layers += 1
    except Exception as e:
        output_lines.append(f"\n{gpkg}")
        output_lines.append(f"  [ERROR: {e}]")

output_lines.append(f"\n{'=' * 80}")
output_lines.append(f"Total .gpkg files: {len(gpkg_files)}")
output_lines.append(f"Total layers: {total_layers}")

# Write to file
out_path = r'C:\Users\qsp\.kimi_openclaw\workspace\all_layers_list.txt'
with open(out_path, 'w', encoding='utf-8') as f:
    f.write('\n'.join(output_lines))

print('\n'.join(output_lines))
print(f"\nAlso saved to: {out_path}")
