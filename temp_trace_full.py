import sqlite3
import struct
import math

def parse_point(wkb_bytes):
    """Parse a WKB Point from GeoPackage geometry (after GP header + SRID)."""
    # Skip GP header (4 bytes) + SRID (4 bytes) = 8 bytes
    wkb = wkb_bytes[8:]
    byte_order = wkb[0]
    bo = '<' if byte_order == 1 else '>'
    x = struct.unpack(bo + 'd', wkb[5:13])[0]
    y = struct.unpack(bo + 'd', wkb[13:21])[0]
    return (x, y)

def parse_linestring(wkb_bytes):
    """Parse a WKB LineString from GeoPackage geometry. Returns list of (x,y) points."""
    wkb = wkb_bytes[8:]  # Skip GP header + SRID
    byte_order = wkb[0]
    bo = '<' if byte_order == 1 else '>'
    geom_type = struct.unpack(bo + 'I', wkb[1:5])[0]
    
    if geom_type == 2:  # LineString
        num_points = struct.unpack(bo + 'I', wkb[5:9])[0]
        points = []
        offset = 9
        for i in range(num_points):
            x = struct.unpack(bo + 'd', wkb[offset:offset+8])[0]
            y = struct.unpack(bo + 'd', wkb[offset+8:offset+16])[0]
            points.append((x, y))
            offset += 16
        return points
    else:
        return []

def dist(p1, p2):
    return math.sqrt((p1[0]-p2[0])**2 + (p1[1]-p2[1])**2)

path = r'C:\VUMATEL drive\all sites QGIS\all zones  CRC35\New all zones s35\New all zones s35\Ga-Magowa Zone 2 HLD_REV.0.5.gpkg'
conn = sqlite3.connect(path)
cursor = conn.cursor()

# === STEP 1: Get premise ===
cursor.execute("SELECT fid, geom, Name FROM 'Premise data' WHERE Name = '3PP5+8PC'")
fid, geom, name = cursor.fetchone()
premise_pt = parse_point(geom)
print(f"=== PREMISE ===")
print(f"Name: {name}")
print(f"Coordinates: X={premise_pt[0]:.2f}, Y={premise_pt[1]:.2f}")

# === STEP 2: Find nearest drop cable endpoint ===
cursor.execute("SELECT fid, geom, Name FROM 'Drops'")
drops = cursor.fetchall()

best_drop = None
best_drop_dist = float('inf')

for fid_drop, geom_drop, name_drop in drops:
    pts = parse_linestring(geom_drop)
    if not pts:
        continue
    # Check both endpoints
    for pt in [pts[0], pts[-1]]:
        d = dist(premise_pt, pt)
        if d < best_drop_dist:
            best_drop_dist = d
            best_drop = (fid_drop, name_drop, pts)

print(f"\n=== DROP CABLE ===")
print(f"Name: {best_drop[1]}")
print(f"Distance to premise: {best_drop_dist:.2f}m")
print(f"Endpoints: start=({best_drop[2][0][0]:.2f}, {best_drop[2][0][1]:.2f}) -> end=({best_drop[2][-1][0]:.2f}, {best_drop[2][-1][1]:.2f})")

# The endpoint that's NOT the premise is the DJ side
drop_start = best_drop[2][0]
drop_end = best_drop[2][-1]
if dist(premise_pt, drop_start) < dist(premise_pt, drop_end):
    dj_side = drop_end
else:
    dj_side = drop_start
print(f"DJ-side endpoint: ({dj_side[0]:.2f}, {dj_side[1]:.2f})")

# === STEP 3: Find nearest DJ to the drop's non-premise endpoint ===
cursor.execute("SELECT fid, geom, Name FROM 'Distribution_joints'")
djs = cursor.fetchall()

best_dj = None
best_dj_dist = float('inf')

for fid_dj, geom_dj, name_dj in djs:
    dj_pt = parse_point(geom_dj)
    d = dist(dj_side, dj_pt)
    if d < best_dj_dist:
        best_dj_dist = d
        best_dj = (fid_dj, name_dj, dj_pt)

print(f"\n=== DISTRIBUTION JOINT ===")
print(f"Name: {best_dj[1]}")
print(f"Distance to drop endpoint: {best_dj_dist:.2f}m")
print(f"Coordinates: X={best_dj[2][0]:.2f}, Y={best_dj[2][1]:.2f}")

# === STEP 4: Find distribution cables connected to this DJ ===
cursor.execute("SELECT fid, geom, Name FROM 'Distribution'")
dcs = cursor.fetchall()

dj_pt = best_dj[2]
connected_dcs = []

for fid_dc, geom_dc, name_dc in dcs:
    pts = parse_linestring(geom_dc)
    if not pts:
        continue
    # Check if either endpoint is near the DJ
    for pt in [pts[0], pts[-1]]:
        d = dist(dj_pt, pt)
        if d < 5.0:  # 5m tolerance
            connected_dcs.append((fid_dc, name_dc, pts, pt))
            break

print(f"\n=== DISTRIBUTION CABLES connected to DJ ===")
for dc in connected_dcs:
    print(f"  {dc[1]}")

# === STEP 5: Find the Feeder Joint GMGZ2_FJ01_AG01 ===
cursor.execute("SELECT fid, geom, Name FROM 'Feeder Aggregation' WHERE Name = 'GMGZ2_FJ01_AG01'")
fj = cursor.fetchone()
fj_pt = parse_point(fj[1])
print(f"\n=== FEEDER JOINT ===")
print(f"Name: {fj[2]}")
print(f"Coordinates: X={fj_pt[0]:.2f}, Y={fj_pt[1]:.2f}")

# === STEP 6: Trace from DJ through distribution cables to FJ ===
# For each connected DC, find which endpoint is near the FJ
print(f"\n=== TRACE FROM DJ TO FJ ===")
for fid_dc, name_dc, pts, dj_endpoint in connected_dcs:
    other_end = pts[-1] if dist(dj_pt, pts[0]) < 5.0 else pts[0]
    dist_to_fj = dist(other_end, fj_pt)
    print(f"  DC: {name_dc}")
    print(f"    DJ-end: ({dj_endpoint[0]:.2f}, {dj_endpoint[1]:.2f})")
    print(f"    Other-end: ({other_end[0]:.2f}, {other_end[1]:.2f})")
    print(f"    Distance to FJ: {dist_to_fj:.2f}m")
    if dist_to_fj < 5.0:
        print(f"    *** CONNECTS TO FJ GMGZ2_FJ01_AG01 ***")

# === STEP 7: Find poles along the path ===
# Get all poles (6m, 7m, 9m)
all_poles = []
for pole_table in ['Poles 6m', 'Poles 7m', 'poles 9m']:
    try:
        cursor.execute(f"SELECT fid, geom, Name FROM '{pole_table}'")
        for fid_p, geom_p, name_p in cursor.fetchall():
            pt = parse_point(geom_p)
            all_poles.append((name_p, pt, pole_table))
    except:
        pass

# For the DC that connects DJ to FJ, find poles within 5m of the line
print(f"\n=== POLES ALONG THE PATH ===")
for fid_dc, name_dc, pts, dj_endpoint in connected_dcs:
    other_end = pts[-1] if dist(dj_pt, pts[0]) < 5.0 else pts[0]
    dist_to_fj = dist(other_end, fj_pt)
    
    if dist_to_fj < 5.0:
        # This DC connects DJ to FJ - find poles near it
        path_poles = []
        for pole_name, pole_pt, pole_table in all_poles:
            # Check distance from pole to any point on the line
            min_d = float('inf')
            for i in range(len(pts)-1):
                # Distance from point to line segment
                x1, y1 = pts[i]
                x2, y2 = pts[i+1]
                px, py = pole_pt
                # Project point onto line segment
                dx, dy = x2-x1, y2-y1
                if dx == 0 and dy == 0:
                    d = dist((px, py), (x1, y1))
                else:
                    t = max(0, min(1, ((px-x1)*dx + (py-y1)*dy) / (dx*dx + dy*dy)))
                    proj_x = x1 + t*dx
                    proj_y = y1 + t*dy
                    d = dist((px, py), (proj_x, proj_y))
                min_d = min(min_d, d)
            
            if min_d < 5.0:
                path_poles.append((pole_name, pole_table, min_d))
        
        path_poles.sort(key=lambda x: x[2])
        print(f"  DC: {name_dc}")
        print(f"  Poles ({len(path_poles)}):")
        for p in path_poles:
            print(f"    {p[0]} ({p[1]}, dist={p[2]:.2f}m)")

conn.close()
print("\nDone.")
