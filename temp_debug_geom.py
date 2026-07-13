import sqlite3
import struct

path = r'C:\VUMATEL drive\all sites QGIS\all zones  CRC35\New all zones s35\New all zones s35\Ga-Magowa Zone 2 HLD_REV.0.5.gpkg'
conn = sqlite3.connect(path)
cursor = conn.cursor()

# Check a sample drop geometry
cursor.execute("SELECT fid, geom, Name FROM 'Drops' LIMIT 3")
for fid, geom, name in cursor.fetchall():
    print(f"Drop: {name}")
    print(f"  First 30 bytes: {geom[:30].hex()}")
    print(f"  Length: {len(geom)}")
    
    # Parse GP header
    gp_magic = geom[:4]
    srid = struct.unpack('<I', geom[4:8])[0]
    print(f"  GP magic: {gp_magic}, SRID: {srid}")
    
    # Parse WKB
    wkb = geom[8:]
    byte_order = wkb[0]
    bo = '<' if byte_order == 1 else '>'
    geom_type = struct.unpack(bo + 'I', wkb[1:5])[0]
    print(f"  WKB byte order: {byte_order}, geom type: {geom_type}")
    
    if geom_type == 1:  # Point
        x = struct.unpack(bo + 'd', wkb[5:13])[0]
        y = struct.unpack(bo + 'd', wkb[13:21])[0]
        print(f"  Point: ({x:.2f}, {y:.2f})")
    elif geom_type == 2:  # LineString
        num_pts = struct.unpack(bo + 'I', wkb[5:9])[0]
        print(f"  LineString with {num_pts} points")
        for i in range(min(3, num_pts)):
            offset = 9 + i*16
            x = struct.unpack(bo + 'd', wkb[offset:offset+8])[0]
            y = struct.unpack(bo + 'd', wkb[offset+8:offset+16])[0]
            print(f"    P{i}: ({x:.2f}, {y:.2f})")
    elif geom_type == 5:  # MultiLineString
        print(f"  MultiLineString!")
        num_lines = struct.unpack(bo + 'I', wkb[5:9])[0]
        print(f"  Contains {num_lines} linestrings")
    else:
        print(f"  Unknown geometry type: {geom_type}")
    print()

conn.close()
