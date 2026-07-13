import sqlite3
import os

# Focus on Ga-Magowa Zone 2 file
path = r'C:\VUMATEL drive\all sites QGIS\all zones  CRC35\New all zones s35\New all zones s35\Ga-Magowa Zone 2 HLD_REV.0.5.gpkg'
conn = sqlite3.connect(path)
cursor = conn.cursor()

# List all columns in Premise data
cursor.execute("PRAGMA table_info('Premise data')")
print("Premise data columns:")
for col in cursor.fetchall():
    print(f"  {col[1]} ({col[2]})")

# Search for any premise starting with 3PP5
cursor.execute("SELECT Name, description, Block, Google_Plus_Code FROM 'Premise data' WHERE Name LIKE '3PP5%'")
results = cursor.fetchall()
print(f"\nPremises starting with '3PP5': {len(results)} found")
for r in results:
    print(f"  Name={r[0]}, Block={r[2]}, PlusCode={r[3]}")

# Search for the specific one the user asked for
cursor.execute("SELECT * FROM 'Premise data' WHERE Name = '3PP5+8PC'")
if cursor.fetchone():
    print("\nFOUND 3PP5+8PC")
else:
    print("\n3PP5+8PC NOT FOUND in this file")

# Also check all text columns
cursor.execute("PRAGMA table_info('Premise data')")
cols = [c[1] for c in cursor.fetchall()]
print(f"\nSearching all columns for '8PC'...")
for c in cols:
    try:
        cursor.execute(f"SELECT Name FROM 'Premise data' WHERE CAST({c} AS TEXT) LIKE '%8PC%'")
        found = cursor.fetchall()
        if found:
            print(f"  Column '{c}': {found}")
    except:
        pass

# List all premises in the file
cursor.execute("SELECT Name FROM 'Premise data' ORDER BY Name")
all_names = [r[0] for r in cursor.fetchall() if r[0]]
print(f"\nTotal premises: {len(all_names)}")
print(f"First 20: {all_names[:20]}")
print(f"Last 20: {all_names[-20:]}")

conn.close()
