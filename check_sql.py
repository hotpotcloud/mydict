"""Check imported SQL data quality."""
import sqlite3
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
db = r'C:\Users\eason\AppData\Roaming\com.dict.app\dict.db'
conn = sqlite3.connect(db)
cur = conn.cursor()

# Show table schema
cur.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name='words'")
print('=== words table schema ===')
row = cur.fetchone()
print(row[0] if row else 'No schema found')
print()

# Show sample imported data
cur.execute('SELECT id, word, phonetic_us, definition, examples FROM words WHERE id > 199 LIMIT 5')
print('=== Sample imported rows ===')
for row in cur.fetchall():
    w, p, d, e = row[1], row[2], row[3][:80] if row[3] else '', row[4][:30] if row[4] else None
    print(f'id={row[0]}, word="{w}", phonetic="{p}", def="{d}...", examples="{e}"')
print()

# Show indexes
cur.execute("SELECT sql FROM sqlite_master WHERE type='index' AND tbl_name='words'")
print('=== Indexes on words ===')
for row in cur.fetchall():
    print(row[0])
print()

# Data quality checks
checks = [
    ('Empty word', 'SELECT COUNT(*) FROM words WHERE word IS NULL OR word = ""'),
    ('Empty definition', 'SELECT COUNT(*) FROM words WHERE definition IS NULL OR definition = ""'),
    ('Has phonetic_us', 'SELECT COUNT(*) FROM words WHERE phonetic_us IS NOT NULL AND phonetic_us != ""'),
    ('Has examples', 'SELECT COUNT(*) FROM words WHERE examples IS NOT NULL AND examples != ""'),
    ('Distinct words', 'SELECT COUNT(DISTINCT word) FROM words'),
    ('Total rows', 'SELECT COUNT(*) FROM words'),
]

print('=== Data quality ===')
for name, sql in checks:
    cur.execute(sql)
    print(f'{name}: {cur.fetchone()[0]}')

conn.close()
