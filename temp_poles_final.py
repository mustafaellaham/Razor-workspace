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

sources = {'Description': 0, 'Length': 0, 'desc': 0, 'Name': 0, 'plaintext': 0, 'unknown': 0}

for name, desc in rows:
    height = None
    source = None
    
    # Method 1: HTML with Description row (BDM style: <td>Description</td><td>9m</td>)
    if desc and '<td' in desc:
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
    
    # Method 2: HTML with Length row (GMGZ style: <td>Length</td><td>6</td>)
    if height is None and desc and '<td' in desc:
        match = re.search(r'<td>\s*Length\s*</td>\s*<td>\s*(\d+)\s*</td>', desc, re.IGNORECASE | re.DOTALL)
        if match:
            h = int(match.group(1))
            if h in [6, 7, 9]:
                height = h
                source = 'Length'
    
    # Method 3: HTML with desc row (GMGZ style: <td>desc</td><td>GMGZ1_P0354_6m</td>)
    if height is None and desc and '<td' in desc:
        match = re.search(r'<td>\s*desc\s*</td>\s*<td>\s*([^<]+?)\s*</td>', desc, re.IGNORECASE | re.DOTALL)
        if match:
            value = match.group(1).strip()
            h_match = re.search(r'_(\d+)m$', value)
            if h_match:
                h = int(h_match.group(1))
                if h in [6, 7, 9]:
                    height = h
                    source = 'desc'
    
    # Method 4: Plain text description (just a number like "6", "7", "9")
    if height is None and desc and '<td' not in desc:
        value = desc.strip()
        if value.isdigit():
            h = int(value)
            if h in [6, 7, 9]:
                height = h
                source = 'plaintext'
        elif value.endswith('m'):
            h_str = value[:-1]
            if h_str.isdigit():
                h = int(h_str)
                if h in [6, 7, 9]:
                    height = h
                    source = 'plaintext'
    
    # Method 5: Name column ending with _6m, _7m, _9m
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
        source = 'unknown'
    
    if source:
        sources[source] = sources.get(source, 0) + 1

print("=" * 60)
print("POLE HEIGHT COUNT (FINAL - ALL METHODS)")
print("=" * 60)
print(f"6m poles:  {count_6m}")
print(f"7m poles:  {count_7m}")
print(f"9m poles:  {count_9m}")
print(f"Other/unknown: {count_other}")
print(f"Total:     {count_6m + count_7m + count_9m + count_other}")
print(f"Expected:  {len(rows)}")
print(f"\nSources breakdown:")
for k, v in sources.items():
    if v > 0:
        print(f"  {k}: {v}")

conn.close()
