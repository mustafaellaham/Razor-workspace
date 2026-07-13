import sqlite3
import re

path = r'C:\VUMATEL drive\all sites QGIS\all zones  CRC35\New all zones s35\New all zones s35\all poles.gpkg'
conn = sqlite3.connect(path)
cursor = conn.cursor()

cursor.execute('SELECT Name, description FROM "all_poles"')
rows = cursor.fetchall()

count_6m = 0
count_7m = 0
count_9m = 0
count_other = 0
no_desc = 0

desc_values = {}

for name, desc in rows:
    if desc:
        # Look for <td>Description</td> followed by <td>VALUE</td>
        match = re.search(r'<td>\s*Description\s*</td>\s*<td>\s*([^<]+?)\s*</td>', desc, re.IGNORECASE | re.DOTALL)
        if match:
            value = match.group(1).strip()
            # Parse the value
            if value.endswith('m'):
                h_str = value[:-1]
                if h_str.isdigit():
                    h = int(h_str)
                    if h == 6:
                        count_6m += 1
                    elif h == 7:
                        count_7m += 1
                    elif h == 9:
                        count_9m += 1
                    else:
                        count_other += 1
                else:
                    count_other += 1
            elif value.isdigit():
                h = int(value)
                if h == 6:
                    count_6m += 1
                elif h == 7:
                    count_7m += 1
                elif h == 9:
                    count_9m += 1
                else:
                    count_other += 1
            else:
                count_other += 1
                # Track unique non-standard values
                desc_values[value] = desc_values.get(value, 0) + 1
        else:
            # Try alternate patterns
            # Look for <td>desc</td> followed by <td>VALUE</td>
            match = re.search(r'<td>\s*desc\s*</td>\s*<td>\s*([^<]+?)\s*</td>', desc, re.IGNORECASE | re.DOTALL)
            if match:
                value = match.group(1).strip()
                # Try to extract height from value like "GMGZ1_P0354_6m"
                h_match = re.search(r'_(\d+)m$', value)
                if h_match:
                    h = int(h_match.group(1))
                    if h == 6:
                        count_6m += 1
                    elif h == 7:
                        count_7m += 1
                    elif h == 9:
                        count_9m += 1
                    else:
                        count_other += 1
                else:
                    count_other += 1
                    desc_values[value] = desc_values.get(value, 0) + 1
            else:
                no_desc += 1
    else:
        no_desc += 1

print("=" * 60)
print("POLE HEIGHT COUNT (from Description HTML row)")
print("=" * 60)
print(f"6m poles:  {count_6m}")
print(f"7m poles:  {count_7m}")
print(f"9m poles:  {count_9m}")
print(f"Other/unknown: {count_other}")
print(f"No description: {no_desc}")
print(f"Total:     {count_6m + count_7m + count_9m + count_other + no_desc}")
print(f"Expected:  {len(rows)}")

if desc_values:
    print(f"\nOther Description values (non-standard):")
    for val, cnt in sorted(desc_values.items(), key=lambda x: -x[1])[:20]:
        print(f"  '{val}': {cnt}")

conn.close()
