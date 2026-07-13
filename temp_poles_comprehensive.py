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

other_values = {}

for name, desc in rows:
    if not desc:
        no_desc += 1
        continue
    
    height = None
    source = None
    
    # Method 1: Look for <td>Description</td> followed by <td>6m</td> etc. (BDM style)
    match = re.search(r'<td>\s*Description\s*</td>\s*<td>\s*([^<]+?)\s*</td>', desc, re.IGNORECASE | re.DOTALL)
    if match:
        value = match.group(1).strip()
        source = 'Description'
        if value.endswith('m'):
            h_str = value[:-1]
            if h_str.isdigit():
                h = int(h_str)
                if h in [6, 7, 9]:
                    height = h
        elif value.isdigit():
            h = int(value)
            if h in [6, 7, 9]:
                height = h
    
    # Method 2: Look for <td>Length</td> followed by <td>6</td> etc. (GMGZ style)
    if height is None:
        match = re.search(r'<td>\s*Length\s*</td>\s*<td>\s*(\d+)\s*</td>', desc, re.IGNORECASE | re.DOTALL)
        if match:
            h = int(match.group(1))
            if h in [6, 7, 9]:
                height = h
                source = 'Length'
    
    # Method 3: Look for <td>desc</td> followed by <td>GMGZ1_P0354_6m</td> etc.
    if height is None:
        match = re.search(r'<td>\s*desc\s*</td>\s*<td>\s*([^<]+?)\s*</td>', desc, re.IGNORECASE | re.DOTALL)
        if match:
            value = match.group(1).strip()
            h_match = re.search(r'_(\d+)m$', value)
            if h_match:
                h = int(h_match.group(1))
                if h in [6, 7, 9]:
                    height = h
                    source = 'desc'
    
    # Method 4: Check Name column for _6m, _7m, _9m suffix
    if height is None and name:
        h_match = re.search(r'_(\d+)m$', name)
        if h_match:
            h = int(h_match.group(1))
            if h in [6, 7, 9]:
                height = h
                source = 'Name'
    
    if height == 6:
        count_6m += 1
    elif height == 7:
        count_7m += 1
    elif height == 9:
        count_9m += 1
    else:
        count_other += 1
        if desc:
            # Extract any Description or Length values for debugging
            match = re.search(r'<td>\s*Description\s*</td>\s*<td>\s*([^<]+?)\s*</td>', desc, re.IGNORECASE | re.DOTALL)
            if match:
                val = match.group(1).strip()
                other_values[val] = other_values.get(val, 0) + 1
            else:
                match = re.search(r'<td>\s*Length\s*</td>\s*<td>\s*(\d+)\s*</td>', desc, re.IGNORECASE | re.DOTALL)
                if match:
                    val = match.group(1).strip()
                    other_values[f'Length={val}'] = other_values.get(f'Length={val}', 0) + 1
                else:
                    match = re.search(r'<td>\s*desc\s*</td>\s*<td>\s*([^<]+?)\s*</td>', desc, re.IGNORECASE | re.DOTALL)
                    if match:
                        val = match.group(1).strip()
                        other_values[val] = other_values.get(val, 0) + 1

print("=" * 60)
print("POLE HEIGHT COUNT (Comprehensive)")
print("=" * 60)
print(f"6m poles:  {count_6m}")
print(f"7m poles:  {count_7m}")
print(f"9m poles:  {count_9m}")
print(f"Other/unknown: {count_other}")
print(f"No description: {no_desc}")
print(f"Total:     {count_6m + count_7m + count_9m + count_other + no_desc}")
print(f"Expected:  {len(rows)}")

if other_values:
    print(f"\nOther values (non-standard heights):")
    for val, cnt in sorted(other_values.items(), key=lambda x: -x[1])[:20]:
        print(f"  '{val}': {cnt}")

conn.close()
