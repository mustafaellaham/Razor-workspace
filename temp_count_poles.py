import sqlite3

path = r'C:\VUMATEL drive\all sites QGIS\all zones  CRC35\New all zones s35\New all zones s35\all poles.gpkg'
conn = sqlite3.connect(path)
cursor = conn.cursor()

cursor.execute("SELECT table_name FROM gpkg_contents")
tables = [r[0] for r in cursor.fetchall()]
print(f"Layers in 'all poles.gpkg': {tables}")

for t in tables:
    cursor.execute(f"SELECT COUNT(*) FROM \"{t}\"")
    cnt = cursor.fetchone()[0]
    print(f"  '{t}': {cnt} features")

conn.close()
