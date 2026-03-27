r"""
Import dict SQL into existing SQLite dict database.
"""
import sqlite3
import re
import sys
import os
import time

SQL_FILE = r'D:\CODE\github-code\dict-database\简明英汉汉英词典.sql'
DB_FILE = r'C:\Users\eason\AppData\Roaming\com.dict.app\dict.db'
BATCH_SIZE = 50000

def parse_mysql_values(text):
    """Parse MySQL INSERT VALUES into list of tuples."""
    # Find all (field1, field2, ...) groups
    # MySQL uses single quotes, with '' for escaped quotes
    rows = []
    i = 0
    n = len(text)
    
    while i < n:
        # Skip whitespace and commas between tuples
        while i < n and text[i] in (' ', '\t', '\n', '\r', ','):
            i += 1
        
        if i >= n or text[i] != '(':
            break
        
        # Parse one tuple
        i += 1  # skip '('
        fields = []
        
        for _ in range(5):  # 5 fields: word, phonetic, part_of_speech, definition, example_links
            while i < n and text[i] in (' ', '\t', '\n', '\r'):
                i += 1
            
            if i >= n:
                break
                
            if text[i] == "'":
                # Parse quoted string
                i += 1
                parts = []
                while i < n:
                    if text[i] == "'" and i + 1 < n and text[i+1] == "'":
                        parts.append("'")
                        i += 2
                    elif text[i] == "'":
                        i += 1
                        break
                    elif text[i] == '\\':
                        if i + 1 < n:
                            parts.append(text[i+1])
                            i += 2
                        else:
                            parts.append('\\')
                            i += 1
                    else:
                        parts.append(text[i])
                        i += 1
                fields.append(''.join(parts))
            else:
                # Unquoted value (empty string or NULL)
                end = i
                while end < n and text[end] not in (',', ')', '\n'):
                    end += 1
                val = text[i:end].strip()
                fields.append(val if val else '')
                i = end
            
            # Skip comma between fields
            if i < n and text[i] == ',':
                i += 1
        
        # Skip closing ')'
        while i < n and text[i] in (' ', '\t', '\n', '\r'):
            i += 1
        if i < n and text[i] == ')':
            i += 1
        
        if len(fields) == 5:
            rows.append(tuple(fields))
    
    return rows

def main():
    # Backup existing DB
    backup = DB_FILE + '.bak'
    if not os.path.exists(backup):
        import shutil
        shutil.copy2(DB_FILE, backup)
        print(f"[OK] Database backed up to {backup}")
    else:
        print(f"[OK] Backup already exists: {backup}")
    
    # Read SQL file
    print(f"[..] Reading SQL file ({os.path.getsize(SQL_FILE)/1024/1024:.1f} MB)...")
    t0 = time.time()
    with open(SQL_FILE, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Find INSERT INTO words VALUES section
    # The VALUES data starts after "VALUES" keyword
    match = re.search(r"INSERT\s+INTO\s+words\s*\([^)]+\)\s+VALUES\s*;", content, re.DOTALL)
    if match:
        values_text = content[match.start():match.end()]
        # Extract text between VALUES and the trailing ;
        idx = values_text.upper().find('VALUES')
        values_text = values_text[idx+6:]
        if values_text.endswith(';'):
            values_text = values_text[:-1]
    else:
        # Try without semicolon (MySQL multi-statement)
        match = re.search(r"INSERT\s+INTO\s+words\s*\([^)]+\)\s+VALUES", content, re.IGNORECASE)
        if match:
            start = match.end()
            # Find the end - look for the next INSERT or end of content
            next_insert = re.search(r"\n\s*INSERT\s+INTO\s+(?!words\b)", content[start:], re.IGNORECASE)
            if next_insert:
                values_text = content[start:start+next_insert.start()]
            else:
                values_text = content[start:]
        else:
            print("[ERROR] Could not find INSERT INTO words statement")
            sys.exit(1)
    
    print(f"[OK] SQL file read in {time.time()-t0:.1f}s, parsing values...")
    t1 = time.time()
    
    # Parse all rows
    rows = parse_mysql_values(values_text)
    print(f"[OK] Parsed {len(rows)} rows in {time.time()-t1:.1f}s")
    
    if not rows:
        print("[ERROR] No rows parsed!")
        sys.exit(1)
    
    # Prepare data for insertion
    # Target: word, phonetic_us, phonetic_uk=NULL, definition (merged with pos), examples
    insert_data = []
    skipped = 0
    for word, phonetic, pos, definition, example_links in rows:
        if not word.strip():
            skipped += 1
            continue
        
        # Merge part_of_speech into definition
        if pos and pos.strip():
            merged_def = f"[{pos}] {definition}"
        else:
            merged_def = definition
        
        # Map example_links to examples
        examples = example_links if example_links and example_links.strip() else None
        
        insert_data.append((word, phonetic or None, merged_def, examples))
    
    print(f"[OK] Prepared {len(insert_data)} records ({skipped} empty words skipped)")
    
    # Insert into SQLite
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    
    # Check existing count
    cur.execute("SELECT COUNT(*) FROM words")
    existing = cur.fetchone()[0]
    print(f"[INFO] Existing words in DB: {existing}")
    
    t2 = time.time()
    inserted = 0
    for i in range(0, len(insert_data), BATCH_SIZE):
        batch = insert_data[i:i+BATCH_SIZE]
        cur.executemany(
            "INSERT OR IGNORE INTO words (word, phonetic_us, definition, examples, difficulty, frequency, created_at, updated_at) VALUES (?, ?, ?, ?, 3, 0, datetime('now'), datetime('now'))",
            batch
        )
        conn.commit()
        inserted += len(batch)
        elapsed = time.time() - t2
        rate = inserted / elapsed if elapsed > 0 else 0
        pct = inserted / len(insert_data) * 100
        print(f"[..] {inserted}/{len(insert_data)} ({pct:.1f}%) - {rate:.0f} rows/s")
    
    cur.execute("SELECT COUNT(*) FROM words")
    total = cur.fetchone()[0]
    conn.close()
    
    elapsed = time.time() - t2
    print(f"\n[DONE] Imported {inserted} records in {elapsed:.1f}s")
    print(f"[INFO] Total words in DB now: {total}")

if __name__ == '__main__':
    main()
