"""Import examples table and link to words via word_links."""
import sqlite3, re, sys, io, time

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
DB = r'C:\Users\eason\AppData\Roaming\com.dict.app\dict.db'
SQL_FILE = r'D:\CODE\github-code\dict-database\简明英汉汉英词典.sql'

with open(SQL_FILE, 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Line 69 has the examples VALUES (0-indexed: 68)
values_text = lines[68]  # ~3.3MB
if values_text.strip().endswith(';'):
    values_text = values_text.strip()[:-1]

print(f'Parsing examples: {len(values_text)} bytes...')
t0 = time.time()

# Parse tuples: (origin, translation, word_links)
rows = []
word_link_map = {}  # word_id -> [(origin, translation)]
i = 0
n = len(values_text)
while i < n:
    while i < n and values_text[i] in (' ', '\t', '\n', '\r', ','):
        i += 1
    if i >= n or values_text[i] != '(':
        break
    i += 1
    fields = []
    for _ in range(3):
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
    if len(fields) == 3:
        origin, translation, word_links = fields
        rows.append((origin, translation, word_links))
        # word_links may have multiple IDs like "4,5"
        for wid_str in word_links.split(','):
            wid_str = wid_str.strip()
            if wid_str:
                try:
                    wid = int(wid_str)
                    if wid not in word_link_map:
                        word_link_map[wid] = []
                    word_link_map[wid].append((origin, translation))
                except ValueError:
                    pass

print(f'Parsed {len(rows)} examples in {time.time()-t0:.1f}s')
print(f'Linked to {len(word_link_map)} unique word IDs')

# Insert into SQLite
conn = sqlite3.connect(DB)
cur = conn.cursor()

# Recreate examples table with proper schema
cur.execute("DROP TABLE IF EXISTS examples")
cur.execute("""CREATE TABLE examples (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    origin TEXT NOT NULL,
    translation TEXT,
    word_id INTEGER,
    FOREIGN KEY (word_id) REFERENCES words(id)
)""")
conn.commit()

# Insert all examples with word_id
BATCH = 50000
insert_data = []
for origin, translation, word_links in rows:
    # Use first word_link as the primary word_id
    first_wid = None
    for wid_str in word_links.split(','):
        wid_str = wid_str.strip()
        if wid_str:
            try:
                first_wid = int(wid_str)
                break
            except ValueError:
                pass
    insert_data.append((origin, translation, first_wid))

inserted = 0
for j in range(0, len(insert_data), BATCH):
    batch = insert_data[j:j+BATCH]
    cur.executemany("INSERT INTO examples (origin, translation, word_id) VALUES (?, ?, ?)", batch)
    conn.commit()
    inserted += len(batch)

print(f'Inserted {inserted} examples into table')

# Now update words.examples with actual sentence text from word_link_map
print('Linking example sentences to words...')
t1 = time.time()

# Get words that have example_links (IDs into old examples table)
cur.execute("SELECT id, examples FROM words WHERE examples IS NOT NULL AND examples != ''")
words_with_links = cur.fetchall()
print(f'Words with example_links: {len(words_with_links)}')

updated = 0
# Build lookup: old_example_id -> (origin, translation)
example_by_id = {}
for idx, (origin, translation, _) in enumerate(rows):
    example_by_id[idx + 1] = (origin, translation)  # IDs start from 1

for word_id, ex_links in words_with_links:
    sentences = []
    for eid_str in ex_links.split(','):
        eid_str = eid_str.strip()
        if not eid_str:
            continue
        try:
            eid = int(eid_str)
            if eid in example_by_id:
                origin, translation = example_by_id[eid]
                sentences.append(f"{origin}\n{translation}")
        except ValueError:
            pass
    if sentences:
        joined = '\n\n'.join(sentences[:3])
        cur.execute("UPDATE words SET examples = ? WHERE id = ?", (joined, word_id))
        updated += 1
        if updated % 5000 == 0:
            conn.commit()
            print(f'  Linked {updated}/{len(words_with_links)}...')

conn.commit()
print(f'Updated {updated} words with example sentences in {time.time()-t1:.1f}s')

# Final stats
print('\n=== Final Stats ===')
cur.execute("SELECT COUNT(*) FROM words")
print(f'Total words: {cur.fetchone()[0]}')
cur.execute("SELECT COUNT(*) FROM words WHERE examples IS NOT NULL AND examples != ''")
print(f'Words with examples: {cur.fetchone()[0]}')
cur.execute("SELECT COUNT(*) FROM examples")
print(f'Total examples: {cur.fetchone()[0]}')

# Test
print('\n=== Test queries ===')
for w in ['happy', 'computer', 'love', 'beautiful']:
    cur.execute("SELECT word, substr(phonetic_us,1,30), substr(definition,1,50), substr(examples,1,120) FROM words WHERE word = ? COLLATE NOCASE LIMIT 1", (w,))
    r = cur.fetchone()
    if r:
        ex = r[3][:100].replace('\n',' | ') if r[3] else 'N/A'
        print(f'  "{r[0]}": [{r[1]}] {r[2]}... => ex: {ex}')
    else:
        print(f'  "{w}": NOT FOUND')

conn.close()
print('\n[DONE]')
