"""Fix dictionary database issues."""
import sqlite3
import re
import sys
import io
import time

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
DB = r'C:\Users\eason\AppData\Roaming\com.dict.app\dict.db'
SQL_FILE = r'D:\CODE\github-code\dict-database\简明英汉汉英词典.sql'

conn = sqlite3.connect(DB)
cur = conn.cursor()

# 1. Delete duplicate index
print('=== 1. Fix duplicate index ===')
cur.execute("SELECT name FROM sqlite_master WHERE type='index' AND tbl_name='words'")
indexes = [r[0] for r in cur.fetchall()]
print(f'Indexes found: {indexes}')
if 'idx_word' in indexes and 'idx_words_word' in indexes:
    cur.execute("DROP INDEX idx_word")
    print('[OK] Dropped duplicate index idx_word')
conn.commit()

# 2. Delete 15 rows with empty definition
print('\n=== 2. Fix empty definitions ===')
cur.execute("SELECT COUNT(*) FROM words WHERE definition IS NULL OR definition = ''")
empty_count = cur.fetchone()[0]
if empty_count > 0:
    cur.execute("DELETE FROM words WHERE definition IS NULL OR definition = ''")
    conn.commit()
    print(f'[OK] Deleted {empty_count} rows with empty definition')
else:
    print('[OK] No empty definitions found')

# 3. Import examples table and link to words
print('\n=== 3. Import examples table ===')
cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='examples'")
if cur.fetchone():
    print('[OK] examples table already exists')
else:
    cur.execute("""CREATE TABLE IF NOT EXISTS examples (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        word TEXT,
        sentence TEXT
    )""")
    conn.commit()
    print('[OK] Created examples table')

# Parse examples from source SQL
with open(SQL_FILE, 'r', encoding='utf-8') as f:
    content = f.read()

# Find INSERT INTO examples statement
import_match = re.search(r"INSERT\s+INTO\s+examples\s*\([^)]+\)\s+VALUES\s*;", content, re.DOTALL)
if not import_match:
    import_match = re.search(r"INSERT\s+INTO\s+examples\s*\([^)]+\)\s+VALUES", content, re.IGNORECASE | re.DOTALL)

if import_match:
    start = import_match.end()
    # Find end - next statement or end
    rest = content[start:]
    # Find the trailing ; or next CREATE/INSERT
    semi_pos = rest.find(';')
    if semi_pos > 0:
        values_text = rest[:semi_pos]
    else:
        values_text = rest
    
    print(f'[..] Parsing examples data ({len(values_text)} bytes)...')
    t0 = time.time()
    
    # Parse tuples - 3 fields: word, sentence, (auto id)
    # Check the column order from CREATE TABLE
    cols_match = re.search(r"CREATE TABLE.*?examples\s*\((.*?)\)", content, re.DOTALL | re.IGNORECASE)
    if cols_match:
        cols_def = cols_match.group(1)
        print(f'Examples table columns def: {cols_def[:200]}')
    
    # The INSERT INTO examples columns
    cols_match2 = re.search(r"INSERT\s+INTO\s+examples\s*\(([^)]+)\)", content, re.IGNORECASE)
    if cols_match2:
        cols = [c.strip().strip('`') for c in cols_match2.group(1).split(',')]
        print(f'INSERT columns: {cols}')
    
    # Parse tuples from values_text
    rows = []
    i = 0
    n = len(values_text)
    while i < n:
        while i < n and values_text[i] in (' ', '\t', '\n', '\r', ','):
            i += 1
        if i >= n or values_text[i] != '(':
            break
        i += 1
        fields = []
        for _ in range(2):  # 2 fields
            while i < n and values_text[i] in (' ', '\t', '\n', '\r'):
                i += 1
            if i >= n:
                break
            if values_text[i] == "'":
                i += 1
                parts = []
                while i < n:
                    if values_text[i] == "'" and i + 1 < n and values_text[i+1] == "'":
                        parts.append("'")
                        i += 2
                    elif values_text[i] == "'":
                        i += 1
                        break
                    elif values_text[i] == '\\':
                        if i + 1 < n:
                            parts.append(values_text[i+1])
                            i += 2
                        else:
                            parts.append('\\')
                            i += 1
                    else:
                        parts.append(values_text[i])
                        i += 1
                fields.append(''.join(parts))
            else:
                end = i
                while end < n and values_text[end] not in (',', ')', '\n'):
                    end += 1
                val = values_text[i:end].strip()
                fields.append(val if val else '')
                i = end
            if i < n and values_text[i] == ',':
                i += 1
        while i < n and values_text[i] in (' ', '\t', '\n', '\r'):
            i += 1
        if i < n and values_text[i] == ')':
            i += 1
        if len(fields) == 2:
            rows.append((fields[0], fields[1]))
    
    print(f'[OK] Parsed {len(rows)} examples in {time.time()-t0:.1f}s')
    
    if rows:
        # Insert examples
        cur.execute("SELECT COUNT(*) FROM examples")
        existing_ex = cur.fetchone()[0]
        
        BATCH = 50000
        inserted = 0
        for j in range(0, len(rows), BATCH):
            batch = rows[j:j+BATCH]
            cur.executemany("INSERT OR IGNORE INTO examples (word, sentence) VALUES (?, ?)", batch)
            conn.commit()
            inserted += len(batch)
        
        cur.execute("SELECT COUNT(*) FROM examples")
        total_ex = cur.fetchone()[0]
        print(f'[OK] Inserted {inserted} examples (table now has {total_ex} rows)')
        
        # Now link examples to words: update words.examples with actual sentence text
        print('[..] Linking examples to words...')
        t1 = time.time()
        
        # For each word that has example_links (like "1,2"), replace with actual sentences
        cur.execute("SELECT id, word, examples FROM words WHERE examples IS NOT NULL AND examples != ''")
        words_with_links = cur.fetchall()
        
        updated = 0
        for word_id, word_text, ex_links in words_with_links:
            # ex_links is like "1,2" or "3"
            ids = [x.strip() for x in ex_links.split(',')]
            sentences = []
            for eid in ids:
                try:
                    eid_int = int(eid)
                    cur.execute("SELECT sentence FROM examples WHERE id = ?", (eid_int,))
                    row = cur.fetchone()
                    if row and row[0]:
                        sentences.append(row[0])
                except ValueError:
                    pass
            if sentences:
                joined = '\n'.join(sentences[:3])  # Max 3 examples
                cur.execute("UPDATE words SET examples = ? WHERE id = ?", (joined, word_id))
                updated += 1
                if updated % 5000 == 0:
                    conn.commit()
                    print(f'[..] Linked {updated}/{len(words_with_links)} words...')
        
        conn.commit()
        print(f'[OK] Linked examples for {updated} words in {time.time()-t1:.1f}s')
    else:
        print('[INFO] No examples data found')
else:
    print('[INFO] No examples INSERT statement found in SQL file')

# 4. Final stats
print('\n=== Final database stats ===')
cur.execute("SELECT COUNT(*) FROM words")
print(f'Total words: {cur.fetchone()[0]}')
cur.execute("SELECT COUNT(DISTINCT word) FROM words")
print(f'Distinct words: {cur.fetchone()[0]}')
cur.execute("SELECT COUNT(*) FROM words WHERE examples IS NOT NULL AND examples != ''")
print(f'Words with examples: {cur.fetchone()[0]}')
cur.execute("SELECT COUNT(*) FROM examples")
print(f'Total examples: {cur.fetchone()[0]}')

# Test a search
print('\n=== Test queries ===')
for test_word in ['hello', 'computer', 'happy', '跑']:
    cur.execute("SELECT word, phonetic_us, substr(definition, 1, 60), substr(examples, 1, 80) FROM words WHERE word = ? COLLATE NOCASE LIMIT 1", (test_word,))
    row = cur.fetchone()
    if row:
        ex = row[3][:80] if row[3] else 'N/A'
        print(f'  "{row[0]}": {row[1]} | {row[2]}... | ex: {ex}')
    else:
        print(f'  "{test_word}": NOT FOUND')

conn.close()
print('\n[DONE] All fixes applied!')
