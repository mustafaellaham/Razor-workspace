import sqlite3
import struct

path = r'C:\VUMATEL drive\all sites QGIS\all zones  CRC35\New all zones s35\New all zones s35\Ga-Magowa Zone 2 HLD_REV.0.5.gpkg'
conn = sqlite3.connect(path)
cursor = conn.cursor()

def parse_gpkg_geom(geom_bytes):
    """Parse GeoPackage geometry bytes."""
    gp_magic = geom_bytes[0:2]
    version = geom_bytes[2]
    flags = geom_bytes[3]
    
    extended = bool(flags & 0x01)
    empty = bool(flags & 0x02)
    envelope_type = (flags >> 2) & 0x03
    little_endian = bool(flags & 0x10)
    
    offset = 4
    
    # SRID (if extended)
    if extended:
        srid = struct.unpack('<I', geom_bytes[offset:offset+4])[0]
        offset += 4
    else:
        srid = None
    
    # Envelope
    if envelope_type == 1:
        # XY envelope: 4 doubles
        envelope = struct.unpack('<dddd', geom_bytes[offset:offset+32])
        offset += 32
    elif envelope_type == 2:
        envelope = struct.unpack('<dddddd', geom_bytes[offset:offset+48])
        offset += 48
    elif envelope_type == 3:
        envelope = struct.unpack('<dddddddd', geom_bytes[offset:offset+64])
        offset += 64
    else:
        envelope = None
    
    if empty:
        return {'srid': srid, 'envelope': envelope, 'empty': True, 'type': None, 'points': []}
    
    # WKB geometry
    wkb = geom_bytes[offset:]
    bo = '<' if wkb[0] == 1 else '>'
    geom_type = struct.unpack(bo + 'I', wkb[1:5])[0]
    
    # Mask off the Z (1000) and M (2000) flags
    base_type = geom_type & 0x0FFFFFFF
    
    points = []
    if base_type == 1:  # Point
        x = struct.unpack(bo + 'd', wkb[5:13])[0]
        y = struct.unpack(bo + 'd', wkb[13:21])[0]
        points = [(x, y)]
    elif base_type == 2:  # LineString
        num_pts = struct.unpack(bo + 'I', wkb[5:9])[0]
        for i in range(num_pts):
            p_off = 9 + i * 16
            x = struct.unpack(bo + 'd', wkb[p_off:p_off+8])[0]
            y = struct.unpack(bo + 'd', wkb[p_off+8:p_off+16])[0]
            points.append((x, y))
    elif base_type == 5:  # MultiLineString
        num_lines = struct.unpack(bo + 'I', wkb[5:9])[0]
        # For simplicity, just get first linestring
        sub_offset = 9
        for ln in range(min(1, num_lines)):
            sub_bo = '<' if wkb[sub_offset] == 1 else '>'
            sub_type = struct.unpack(sub_bo + 'I', wkb[sub_offset+1:sub_offset+5])[0]
            sub_base = sub_type & 0x0FFFFFFF
            if sub_base == 2:
                num_pts = struct.unpack(sub_bo + 'I', wkb[sub_offset+5:sub_offset+9])[0]
                for i in range(num_pts):
                    p_off = sub_offset + 9 + i * 16
                    x = struct.unpack(sub_bo + 'd', wkb[p_off:p_off+8])[0]
                    y = struct.unpack(sub_bo + 'd', wkb[p_off+8:p_off+16])[0]
                    points.append((x, y))
    
    return {
        'srid': srid,
        'envelope': envelope,
        'empty': empty,
        'type': base_type,
        'points': points
    }

# Test on a few drops
cursor.execute("SELECT fid, geom, Name FROM 'Drops' LIMIT 3")
for fid, geom, name in cursor.fetchall():
    result = parse_gpkg_geom(geom)
    print(f"Drop: {name}")
    print(f"  SRID: {result['srid']}, Type: {result['type']}, Empty: {result['empty']}")
    print(f"  Envelope: {result['envelope']}")
    print(f"  Points ({len(result['points'])}):")
    for i, (x, y) in enumerate(result['points'][:5]):
        print(f"    P{i}: ({x:.2f}, {y:.2f})")
    print()

# Test on premise
cursor.execute("SELECT geom, Name FROM 'Premise data' WHERE Name = '3PP5+8PC'")
geom, name = cursor.fetchone()
result = parse_gpkg_geom(geom)
print(f"Premise: {name}")
print(f"  Type: {result['type']}, Points: {result['points']}")

# Test on Distribution_joints
cursor.execute("SELECT geom, Name FROM 'Distribution_joints' LIMIT 2")
for geom, name in cursor.fetchall():
    result = parse_gpkg_geom(geom)
    print(f"DJ: {name}, Type: {result['type']}, Points: {result['points']}")

conn.close()
