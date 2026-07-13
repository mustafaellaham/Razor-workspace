import sqlite3
import re

conn = sqlite3.connect(r'C:\VUMATEL drive\all sites QGIS\all zones  CRC35\New all zones s35\New all zones s35\all_Distribution_joints_merged.gpkg')
cursor = conn.cursor()

# The layer name is "all Distribution joints"
table_name = '"all Distribution joints"'

# Check columns
cursor.execute(f"PRAGMA table_info({table_name})")
print(f'Columns for {table_name}:')
for col in cursor.fetchall():
    print(col)

# Get a sample of rows to understand the data
cursor.execute(f"SELECT * FROM {table_name} LIMIT 3")
rows = cursor.fetchall()
print(f'\nSample rows ({len(rows)} rows):')
for i, row in enumerate(rows):
    print(f'Row {i}: {row}')

# Get column names for reference
cursor.execute(f"PRAGMA table_info({table_name})")
columns = [col[1] for col in cursor.fetchall()]
print(f'\nColumn names: {columns}')

conn.close()
