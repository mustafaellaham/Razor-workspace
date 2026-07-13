import sqlite3

path = r'C:\VUMATEL drive\all sites QGIS\all zones  CRC35\New all zones s35\New all zones s35\Ga-Magowa Zone 2 HLD_REV.0.5.gpkg'
conn = sqlite3.connect(path)
cursor = conn.cursor()

# List all columns in Premise data
cursor.execute("PRAGMA table_info('Premise data')")
cols = [c[1] for c in cursor.fetchall()]
print("Premise data columns:", cols)

# Search for any premise starting with 3PP5
cursor.execute("SELECT * FROM 'Premise data' WHERE Name LIKE '3PP5%'")
results = cursor.fetchall()
print(f"\nPremises starting with '3PP5': {len(results)} found")
for r in results:
    # Print Name and description
    name_idx = cols.index('Name')
    desc_idx = cols.index('description')
    print(f"  Name={r[name_idx]}, desc={r[desc_idx][:60] if r[desc_idx] else 'None'}")

# Search for the specific one the user asked for
cursor.execute("SELECT * FROM 'Premise data' WHERE Name = '3PP5+8PC'")
found = cursor.fetchone()
if found:
    print("\nFOUND 3PP5+8PC")
    for i, col in enumerate(cols):
        print(f"  {col}: {found[i]}")
else:
    print("\n3PP5+8PC NOT FOUND in Zone 2 Premise data")

# Search all columns for '8PC'
print(f"\nSearching all columns for '8PC'...")
for c in cols:
    try:
        cursor.execute(f"SELECT Name FROM 'Premise data' WHERE CAST({c} AS TEXT) LIKE '%8PC%'")
        found_rows = cursor.fetchall()
        if found_rows:
            print(f"  Column '{c}': {found_rows}")
    except:
        pass

# List all premises in the file
cursor.execute("SELECT Name FROM 'Premise data' ORDER BY Name")
all_names = [r[0] for r in cursor.fetchall() if r[0]]
print(f"\nTotal premises in Zone 2: {len(all_names)}")
print(f"First 20: {all_names[:20]}")
print(f"Last 20: {all_names[-20:]}")

conn.close()
