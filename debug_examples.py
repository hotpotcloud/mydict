"""Debug examples table in source SQL."""
import re, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

SQL_FILE = r'D:\CODE\github-code\dict-database\简明英汉汉英词典.sql'
with open(SQL_FILE, 'r', encoding='utf-8') as f:
    lines = f.readlines()

print(f'Total lines: {len(lines)}')
for i, line in enumerate(lines):
    if 'example' in line.lower():
        print(f'Line {i+1} ({len(line)} chars): {line[:300]}')
    if 'CREATE' in line.upper() and i < 70:
        print(f'Line {i+1} ({len(line)} chars): {line[:300]}')
