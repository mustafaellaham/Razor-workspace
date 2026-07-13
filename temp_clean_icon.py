import sqlite3

conn = sqlite3.connect(r'C:\VUMATEL drive\all sites QGIS\all zones  CRC35\New all zones s35\New all zones s35\all poles.gpkg')
conn.enable_load_extension(True)
conn.load_extension(r'C:\Program Files\QGIS 3.44.11\bin\mod_spatialite.dll')
cursor = conn.cursor()

# 1. Count from Length column (only non-null rows)
print('=== Count from Length column (HTML extracted) ===')
print('Note: Length column only has values for 984 rows out of 7,625 total')
print('')
print('Length | QTY')
print('-------|-----')
cursor.execute('SELECT Length, COUNT(*) FROM all_poles WHERE Length IS NOT NULL GROUP BY Length ORDER BY Length')
for row in cursor.fetchall():
    print(f'{row[0]}m    | {row[1]}')

cursor.execute('SELECT COUNT(*) FROM all_poles WHERE Length IS NULL')
null_count = cursor.fetchone()[0]
print(f'NULL   | {null_count}')
print('')

# 2. Clean icon column - normalize all to Xm format
print('=== Cleaning icon column ===')
# Check current state
cursor.execute('SELECT icon, COUNT(*) FROM all_poles GROUP BY icon')
print('Before:')
for icon, qty in cursor.fetchall():
    print(f'  icon={icon} | QTY={qty}')

# Update: add 'm' to values that don't have it
sql = "UPDATE all_poles SET icon = icon || 'm' WHERE icon IN ('6', '7', '9')"
cursor.execute(sql)
conn.commit()
print(f'  Add m to plain numbers: {cursor.rowcount} rows affected')

# Check after
cursor.execute('SELECT icon, COUNT(*) FROM all_poles GROUP BY icon')
print('After:')
for icon, qty in cursor.fetchall():
    print(f'  icon={icon} | QTY={qty}')

# 3. Final count from clean icon column
print('')
print('=== Final count from clean icon column ===')
print('icon | QTY')
print('-----|-----')
cursor.execute('SELECT icon, COUNT(*) FROM all_poles WHERE icon IS NOT NULL GROUP BY icon ORDER BY icon')
for icon, qty in cursor.fetchall():
    print(f'{icon} | {qty}')

cursor.execute('SELECT COUNT(*) FROM all_poles')
total = cursor.fetchone()[0]
cursor.execute('SELECT COUNT(*) FROM all_poles WHERE icon IS NULL')
null_count = cursor.fetchone()[0]
print(f'NULL | {null_count}')
print(f'Total| {total}')

conn.close()
print('\nDone.')
