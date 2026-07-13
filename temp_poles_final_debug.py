import sqlite3
import re

path = r'C:\VUMATEL drive\all sites QGIS\all zones  CRC35\New all zones s35\New all zones s35\all poles.gpkg'
conn = sqlite3.connect(path)
cursor = conn.cursor()

cursor.execute('SELECT Name, description FROM "all_poles"')
rows = cursor.fetchall()

# Collect samples of no-desc and other poles
no_desc_samples = []
other_samples = []

for name, desc in rows:
    if not desc:
        if len(no_desc_samples) < 3:
            no_desc_samples.append(name)
        continue
    
    height = None
    
    # Method 1
    match = re.search(r'<td>\s*Description\s*</td>\s*<td>\s*([^<]+?)\s*</td>', desc, re.IGNORECASE | re.DOTALL)
    if match:
        value = match.group(1).strip()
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
    
    # Method 2
    if height is None:
        match = re.search(r'<td>\s*Length\s*</td>\s*<td>\s*(\d+)\s*</td>', desc, re.IGNORECASE | re.DOTALL)
        if match:
            h = int(match.group(1))
            if h in [6, 7, 9]:
                height = h
    
    # Method 3
    if height is None:
        match = re.search(r'<td>\s*desc\s*</td>\s*<td>\s*([^<]+?)\s*</td>', desc, re.IGNORECASE | re.DOTALL)
        if match:
            value = match.group(1).strip()
            h_match = re.search(r'_(\d+)m$', value)
            if h_match:
                h = int(h_match.group(1))
                if h in [6, 7, 9]:
                    height = h
    
    # Method 4
    if height is None and name:
        h_match = re.search(r'_(\d+)m$', name)
        if h_match:
            h = int(h_match.group(1))
            if h in [6, 7, 9]:
                height = h
    
    if height is None:
        if len(other_samples) < 3:
            other_samples.append((name, desc[:500]))

print(f"Total rows: {len(rows)}")
print(f"No description sample Names: {no_desc_samples}")

print(f"\n--- Other/unknown samples (HTML didn't match any pattern) ---")
for i, (name, snippet) in enumerate(other_samples, 1):
    print(f"\n{i}. Name: {name}")
    print(f"HTML snippet:\n{snippet}")
    # Extract all key-value pairs
    tds = re.findall(r'<td>([^<]*?)</td>\s*<td>([^<]*?)</td>', snippet, re.DOTALL)
    print("Key-value pairs:")
    for k, v in tds:
        kc = k.strip()
        vc = v.strip()
        if kc or vc:
            print(f"  '{kc}' -> '{vc}'")

conn.close()
