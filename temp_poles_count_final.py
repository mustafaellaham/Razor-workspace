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
no_info = 0

# Debug: collect some samples of each
samples_6m = []
samples_7m = []
samples_9m = []
samples_other = []

for name, desc in rows:
    height = None
    
    # Method 1: Check description for <td>Length</td><td>X</td> where X is 6,7,9
    if desc:
        # Pattern: <td>Length</td><td>6</td> or <td>Length</td>\n<td>6</td>
        m = re.search(r'<td>\s*Length\s*</td>\s*<td>\s*(\d+)\s*</td>', desc, re.IGNORECASE)
        if m:
            h = int(m.group(1))
            if h in [6, 7, 9]:
                height = h
        
        # Method 2: Check for <td>6m</td>, <td>7m</td>, <td>9m</td>
        if height is None:
            for h in [6, 7, 9]:
                if re.search(rf'<td>\s*{h}m\s*</td>', desc, re.IGNORECASE):
                    height = h
                    break
        
        # Method 3: Check description value field like GMGZ1_P0354_6m
        if height is None:
            m = re.search(r'<td>\s*desc\s*</td>\s*<td>[^<]*_(\d+)m\s*</td>', desc, re.IGNORECASE)
            if m:
                h = int(m.group(1))
                if h in [6, 7, 9]:
                    height = h
    
    # Method 4: Check Name column for _6m, _7m, _9m patterns
    if height is None and name:
        m = re.search(r'_(\d+)m$', name)
        if m:
            h = int(m.group(1))
            if h in [6, 7, 9]:
                height = h
    
    if height == 6:
        count_6m += 1
        if len(samples_6m) < 3:
            samples_6m.append((name, desc[:200] if desc else None))
    elif height == 7:
        count_7m += 1
        if len(samples_7m) < 3:
            samples_7m.append((name, desc[:200] if desc else None))
    elif height == 9:
        count_9m += 1
        if len(samples_9m) < 3:
            samples_9m.append((name, desc[:200] if desc else None))
    else:
        if desc:
            count_other += 1
            if len(samples_other) < 3:
                samples_other.append((name, desc[:300] if desc else None))
        else:
            no_info += 1

print("=" * 50)
print("POLE HEIGHT COUNT")
print("=" * 50)
print(f"6m poles:  {count_6m}")
print(f"7m poles:  {count_7m}")
print(f"9m poles:  {count_9m}")
print(f"Other/unknown height: {count_other}")
print(f"No description at all: {no_info}")
print(f"Total:     {count_6m + count_7m + count_9m + count_other + no_info}")
print(f"Expected total: {len(rows)}")

print("\n--- Sample 6m poles ---")
for name, desc in samples_6m:
    print(f"  Name: {name}")

print("\n--- Sample 7m poles ---")
for name, desc in samples_7m:
    print(f"  Name: {name}")

print("\n--- Sample 9m poles ---")
for name, desc in samples_9m:
    print(f"  Name: {name}")

if samples_other:
    print("\n--- Sample 'other' poles (could not determine height) ---")
    for name, desc in samples_other:
        print(f"  Name: {name}")
        print(f"  Desc snippet: {desc}")

conn.close()
