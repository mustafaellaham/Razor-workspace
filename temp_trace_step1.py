import sqlite3
import struct
import math

path = r'C:\VUMATEL drive\all sites QGIS\all zones  CRC35\New all zones s35\New all zones s35\Ga-Magowa Zone 2 HLD_REV.0.5.gpkg'
conn = sqlite3.connect(path)
cursor = conn.cursor()

# 1. Get premise coordinates
cursor.execute("SELECT geom FROM 'Premise data' WHERE Name = '3PP5+8PC'")
premise_geom = cursor.fetchone()[0]
# Parse WKB point
# GP\x00\x01 is the GeoPackage header, then 4 bytes SRID, then WKB
# WKB Point: 01 01 00 00 00 (little endian, type 1 = Point) + 8 bytes X + 8 bytes Y
wkb_start = 8  # skip GP header (4) + SRID (4)
wkb = premise_geom[wkb_start:]
byte_order = wkb[0]
geom_type = struct.unpack('<I' if byte_order == 1 else '>I', wkb[1:5])[0]
x = struct.unpack('<d' if byte_order == 1 else '>d', wkb[5:13])[0]
y = struct.unpack('<d' if byte_order == 1 else '>d', wkb[13:21])[0]
premise_x, premise_y = x, y
print(f"Premise 3PP5+8PC: X={premise_x:.2f}, Y={premise_y:.2f}")

# 2. Check Drops layer structure
cursor.execute("PRAGMA table_info('Drops')")
print(f"\nDrops columns: {[c[1] for c in cursor.fetchall()]}")

# 3. Check Distribution layer structure
cursor.execute("PRAGMA table_info('Distribution')")
print(f"Distribution columns: {[c[1] for c in cursor.fetchall()]}")

# 4. Check Distribution_joints structure
cursor.execute("PRAGMA table_info('Distribution_joints')")
print(f"Distribution_joints columns: {[c[1] for c in cursor.fetchall()]}")

# 5. Check Feeder Aggregation structure
cursor.execute("PRAGMA table_info('Feeder Aggregation')")
print(f"Feeder Aggregation columns: {[c[1] for c in cursor.fetchall()]}")

# 6. Check Poles structure
cursor.execute("PRAGMA table_info('Poles 6m')")
print(f"Poles 6m columns: {[c[1] for c in cursor.fetchall()]}")

conn.close()
print("\nDone.")
