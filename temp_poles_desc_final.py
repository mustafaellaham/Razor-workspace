import sqlite3
import re

path = r'C:\VUMATEL drive\all sites QGIS\all zones  CRC35\New all zones s35\New all zones s35\all poles.gpkg'
conn = sqlite3.connect(path)
cursor = conn.cursor()

cursor.execute('SELECT Name, desc, description FROM "all_poles"')
rows = cursor.fetchall()

counts = {6: 0, 7: 0, 8: 0, 9: 0}
unknown = 0
no_info = 0

unknown_samples = []

for name, desc_col, desc_html in rows:
    height = None
    
    # Method 1: HTML <td>Description</td><td>9m</td> pattern
    if desc_html and '<td' in desc_html:
        match = re.search(r'<td>\s*Description\s*</td>\s*<td>\s*([^<]+?)\s*</td>', desc_html, re.IGNORECASE | re.DOTALL)
        if match:
            value = match.group(1).strip()
            # Handle values like "9m", "8m", "7m", "6m"
            if value.endswith('m'):
                h_str = value[:-1]
                if h_str.isdigit():
                    h = int(h_str)
                    if h in counts:
                        height = h
            # Also handle plain numbers like "9", "8", "7", "6"
            elif value.isdigit():
                h = int(value)
                if h in counts:
                    height = h
    
    # Method 2: desc column (e.g., "GMGZ1_P0354_6m")
    if height is None and desc_col:
        value = str(desc_col).strip()
        match = re.search(r'_(\d+)m$', value)
        if match:
            h = int(match.group(1))
            if h in counts:
                height = h
    
    # Method 3: HTML <td>Length</td><td>6</td> pattern
    if height is None and desc_html and '<td' in desc_html:
        match = re.search(r'<td>\s*Length\s*</td>\s*<td>\s*(\d+)\s*</td>', desc_html, re.IGNORECASE | re.DOTALL)
        if match:
            h = int(match.group(1))
            if h in counts:
                height = h
    
    # Method 4: HTML <td>desc</td><td>GMGZ1_P0354_6m</td> pattern
    if height is None and desc_html and '<td' in desc_html:
        match = re.search(r'<td>\s*desc\s*</td>\s*<td>\s*([^<]+?)\s*</td>', desc_html, re.IGNORECASE | re.DOTALL)
        if match:
            value = match.group(1).strip()
            match2 = re.search(r'_(\d+)m$', value)
            if match2:
                h = int(match2.group(1))
                if h in counts:
                    height = h
    
    # Method 5: Plain text description (just a number like "6", "7", "9")
    if height is None and desc_html and '<td' not in desc_html:
        value = desc_html.strip()
        if value.isdigit():
            h = int(value)
            if h in counts:
                height = h
    
    # Method 6: Name column ending with _6m, _7m, _9m
    if height is None and name:
        match = re.search(r'_(\d+)m$', name)
        if match:
            h = int(match.group(1))
            if h in counts:
                height = h
    
    if height is not None:
        counts[height] += 1
    else:
        unknown += 1
        if desc_html and '<td' in desc_html and len(unknown_samples) < 3:
            unknown_samples.append((name, desc_html[:300]))

print("=" * 60)
print("POLE HEIGHT COUNT (from Description HTML + desc column)")
print("=" * 60)
for h in sorted(counts.keys()):
    print(f"{h}m poles: {counts[h]}")
print(f"Unknown/undetermined: {unknown}")
print(f"Total: {sum(counts.values()) + unknown}")

if unknown_samples:
    print("\n--- Sample unknown poles ---")
    for name, snippet in unknown_samples:
        print(f"Name: {name}")
        print(f"HTML: {snippet[:200]}")

conn.close()
