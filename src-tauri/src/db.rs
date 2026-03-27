use rusqlite::{Connection, Result, params};
use serde::{Deserialize, Serialize};
use std::sync::Mutex;
use tauri::State;

pub struct AppDb(pub Mutex<Connection>);

#[derive(Debug, Serialize, Deserialize, Clone)]
pub struct Word {
    pub id: i64,
    pub word: String,
    pub phonetic_us: Option<String>,
    pub phonetic_uk: Option<String>,
    pub definition: String,
    pub examples: Option<String>,
    pub collocations: Option<String>,
    pub etymology: Option<String>,
    pub difficulty: i32,
    pub frequency: i32,
    pub created_at: String,
    pub updated_at: String,
}

#[derive(Debug, Serialize, Deserialize)]
pub struct Category {
    pub id: i64,
    pub name: String,
    pub color: Option<String>,
    pub is_builtin: bool,
}

#[derive(Debug, Serialize, Deserialize)]
pub struct History {
    pub id: i64,
    pub word_id: i64,
    pub query_time: String,
    pub is_fuzzy: bool,
}

#[derive(Debug, Serialize, Deserialize)]
pub struct Favorite {
    pub id: i64,
    pub word_id: i64,
    pub created_at: String,
}

#[derive(Debug, Serialize, Deserialize)]
pub struct SearchResult {
    pub word: Word,
    pub is_fuzzy: bool,
}

pub fn init_db(conn: &Connection) -> Result<()> {
    conn.execute(
        "CREATE TABLE IF NOT EXISTS words (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            word TEXT NOT NULL,
            phonetic_us TEXT,
            phonetic_uk TEXT,
            definition TEXT NOT NULL,
            examples TEXT,
            collocations TEXT,
            etymology TEXT,
            difficulty INTEGER DEFAULT 3,
            frequency INTEGER DEFAULT 0,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP
        )",
        [],
    )?;

    conn.execute(
        "CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            color TEXT,
            is_builtin INTEGER DEFAULT 0
        )",
        [],
    )?;

    conn.execute(
        "CREATE TABLE IF NOT EXISTS word_categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            word_id INTEGER NOT NULL,
            category_id INTEGER NOT NULL,
            FOREIGN KEY (word_id) REFERENCES words(id),
            FOREIGN KEY (category_id) REFERENCES categories(id),
            UNIQUE(word_id, category_id)
        )",
        [],
    )?;

    conn.execute(
        "CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            word_id INTEGER NOT NULL,
            query_time TEXT DEFAULT CURRENT_TIMESTAMP,
            is_fuzzy INTEGER DEFAULT 0,
            FOREIGN KEY (word_id) REFERENCES words(id)
        )",
        [],
    )?;

    conn.execute(
        "CREATE TABLE IF NOT EXISTS favorites (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            word_id INTEGER NOT NULL UNIQUE,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (word_id) REFERENCES words(id)
        )",
        [],
    )?;

    conn.execute(
        "CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        )",
        [],
    )?;

    // Create indexes
    conn.execute("CREATE INDEX IF NOT EXISTS idx_words_word ON words(word)", [])?;
    conn.execute("CREATE INDEX IF NOT EXISTS idx_history_query_time ON history(query_time)", [])?;

    // Insert default categories
    let default_categories = [
        ("CET4", "#4CAF50", 1),
        ("CET6", "#2196F3", 1),
        ("雅思", "#FF9800", 1),
        ("托福", "#9C27B0", 1),
        ("GRE", "#F44336", 1),
    ];

    for (name, color, is_builtin) in default_categories {
        conn.execute(
            "INSERT OR IGNORE INTO categories (name, color, is_builtin) VALUES (?1, ?2, ?3)",
            params![name, color, is_builtin],
        )?;
    }

    // Insert sample words
    let sample_words = [
        ("hello", "/həˈloʊ/", "/həˈləʊ/", "你好；喂；问候", "Hello, world!", "say hello", "源自古英语", 1, 10),
        ("dictionary", "/ˈdɪkʃəneri/", "/ˈdɪkʃənəri/", "词典；字典", "Please look it up in the dictionary.", "English dictionary", "源自拉丁语", 3, 5),
        ("computer", "/kəmˈpjuːtər/", "/kəmˈpjuːtə/", "计算机；电脑", "I use a computer every day.", "computer science", "源自拉丁语computare", 2, 8),
        ("programming", "/ˈproʊɡræmɪŋ/", "/ˈprəʊɡræmɪŋ/", "编程；程序设计", "Programming is a useful skill.", "computer programming", "来自program", 3, 3),
        ("language", "/ˈlæŋɡwɪdʒ/", "/ˈlæŋɡwɪdʒ/", "语言；语言文字", "English is a global language.", "programming language", "源自拉丁语", 2, 6),
    ];

    for (word, phonetic_us, phonetic_uk, definition, examples, collocations, etymology, difficulty, frequency) in sample_words {
        conn.execute(
            "INSERT OR IGNORE INTO words (word, phonetic_us, phonetic_uk, definition, examples, collocations, etymology, difficulty, frequency, created_at, updated_at)
             VALUES (?1, ?2, ?3, ?4, ?5, ?6, ?7, ?8, ?9, datetime('now'), datetime('now'))",
            params![word, phonetic_us, phonetic_uk, definition, examples, collocations, etymology, difficulty, frequency],
        )?;
    }

    Ok(())
}

#[tauri::command]
pub fn search_word(query: String, db: State<AppDb>) -> Result<Option<SearchResult>, String> {
    let conn = db.0.lock().map_err(|e| e.to_string())?;

    // Exact match first
    let exact: Option<Word> = conn.query_row(
        "SELECT id, word, phonetic_us, phonetic_uk, definition, examples, collocations, etymology, difficulty, frequency, created_at, updated_at
         FROM words WHERE word = ?1 COLLATE NOCASE",
        params![query],
        |row| {
            Ok(Word {
                id: row.get(0)?,
                word: row.get(1)?,
                phonetic_us: row.get(2)?,
                phonetic_uk: row.get(3)?,
                definition: row.get(4)?,
                examples: row.get(5)?,
                collocations: row.get(6)?,
                etymology: row.get(7)?,
                difficulty: row.get(8)?,
                frequency: row.get(9)?,
                created_at: row.get(10)?,
                updated_at: row.get(11)?,
            })
        },
    ).ok();

    if let Some(word) = exact {
        // Update frequency
        conn.execute(
            "UPDATE words SET frequency = frequency + 1, updated_at = datetime('now') WHERE id = ?1",
            params![word.id],
        ).ok();

        // Add to history
        conn.execute(
            "INSERT INTO history (word_id, is_fuzzy) VALUES (?1, 0)",
            params![word.id],
        ).ok();

        return Ok(Some(SearchResult { word, is_fuzzy: false }));
    }

    // Fuzzy search (prefix match)
    let fuzzy_query = format!("{}%", query);
    let mut stmt = conn.prepare(
        "SELECT id, word, phonetic_us, phonetic_uk, definition, examples, collocations, etymology, difficulty, frequency, created_at, updated_at
         FROM words WHERE word LIKE ?1 COLLATE NOCASE ORDER BY frequency DESC LIMIT 10"
    ).map_err(|e| e.to_string())?;

    let words: Vec<Word> = stmt.query_map(params![fuzzy_query], |row| {
        Ok(Word {
            id: row.get(0)?,
            word: row.get(1)?,
            phonetic_us: row.get(2)?,
            phonetic_uk: row.get(3)?,
            definition: row.get(4)?,
            examples: row.get(5)?,
            collocations: row.get(6)?,
            etymology: row.get(7)?,
            difficulty: row.get(8)?,
            frequency: row.get(9)?,
            created_at: row.get(10)?,
            updated_at: row.get(11)?,
        })
    }).map_err(|e| e.to_string())?
    .filter_map(|r| r.ok())
    .collect();

    if !words.is_empty() {
        let word = words[0].clone();

        // Update frequency
        conn.execute(
            "UPDATE words SET frequency = frequency + 1, updated_at = datetime('now') WHERE id = ?1",
            params![word.id],
        ).ok();

        // Add to history
        conn.execute(
            "INSERT INTO history (word_id, is_fuzzy) VALUES (?1, 1)",
            params![word.id],
        ).ok();

        return Ok(Some(SearchResult { word, is_fuzzy: true }));
    }

    Ok(None)
}

#[tauri::command]
pub fn get_word_suggestions(query: String, db: State<AppDb>) -> Result<Vec<Word>, String> {
    let conn = db.0.lock().map_err(|e| e.to_string())?;

    let fuzzy_query = format!("{}%", query);
    let mut stmt = conn.prepare(
        "SELECT id, word, phonetic_us, phonetic_uk, definition, examples, collocations, etymology, difficulty, frequency, created_at, updated_at
         FROM words WHERE word LIKE ?1 COLLATE NOCASE ORDER BY frequency DESC LIMIT 10"
    ).map_err(|e| e.to_string())?;

    let words = stmt.query_map(params![fuzzy_query], |row| {
        Ok(Word {
            id: row.get(0)?,
            word: row.get(1)?,
            phonetic_us: row.get(2)?,
            phonetic_uk: row.get(3)?,
            definition: row.get(4)?,
            examples: row.get(5)?,
            collocations: row.get(6)?,
            etymology: row.get(7)?,
            difficulty: row.get(8)?,
            frequency: row.get(9)?,
            created_at: row.get(10)?,
            updated_at: row.get(11)?,
        })
    }).map_err(|e| e.to_string())?
    .filter_map(|r| r.ok())
    .collect();

    Ok(words)
}

#[tauri::command]
pub fn get_history(db: State<AppDb>) -> Result<Vec<Word>, String> {
    let conn = db.0.lock().map_err(|e| e.to_string())?;

    let mut stmt = conn.prepare(
        "SELECT DISTINCT w.id, w.word, w.phonetic_us, w.phonetic_uk, w.definition, w.examples, w.collocations, w.etymology, w.difficulty, w.frequency, w.created_at, w.updated_at
         FROM history h JOIN words w ON h.word_id = w.id
         ORDER BY h.query_time DESC LIMIT 20"
    ).map_err(|e| e.to_string())?;

    let words = stmt.query_map([], |row| {
        Ok(Word {
            id: row.get(0)?,
            word: row.get(1)?,
            phonetic_us: row.get(2)?,
            phonetic_uk: row.get(3)?,
            definition: row.get(4)?,
            examples: row.get(5)?,
            collocations: row.get(6)?,
            etymology: row.get(7)?,
            difficulty: row.get(8)?,
            frequency: row.get(9)?,
            created_at: row.get(10)?,
            updated_at: row.get(11)?,
        })
    }).map_err(|e| e.to_string())?
    .filter_map(|r| r.ok())
    .collect();

    Ok(words)
}

#[tauri::command]
pub fn toggle_favorite(word_id: i64, db: State<AppDb>) -> Result<bool, String> {
    let conn = db.0.lock().map_err(|e| e.to_string())?;

    let exists: bool = conn.query_row(
        "SELECT 1 FROM favorites WHERE word_id = ?1",
        params![word_id],
        |_| Ok(true),
    ).unwrap_or(false);

    if exists {
        conn.execute("DELETE FROM favorites WHERE word_id = ?1", params![word_id]).map_err(|e| e.to_string())?;
        Ok(false)
    } else {
        conn.execute(
            "INSERT INTO favorites (word_id) VALUES (?1)",
            params![word_id],
        ).map_err(|e| e.to_string())?;
        Ok(true)
    }
}

#[tauri::command]
pub fn get_favorites(db: State<AppDb>) -> Result<Vec<Word>, String> {
    let conn = db.0.lock().map_err(|e| e.to_string())?;

    let mut stmt = conn.prepare(
        "SELECT w.id, w.word, w.phonetic_us, w.phonetic_uk, w.definition, w.examples, w.collocations, w.etymology, w.difficulty, w.frequency, w.created_at, w.updated_at
         FROM favorites f JOIN words w ON f.word_id = w.id
         ORDER BY f.created_at DESC"
    ).map_err(|e| e.to_string())?;

    let words = stmt.query_map([], |row| {
        Ok(Word {
            id: row.get(0)?,
            word: row.get(1)?,
            phonetic_us: row.get(2)?,
            phonetic_uk: row.get(3)?,
            definition: row.get(4)?,
            examples: row.get(5)?,
            collocations: row.get(6)?,
            etymology: row.get(7)?,
            difficulty: row.get(8)?,
            frequency: row.get(9)?,
            created_at: row.get(10)?,
            updated_at: row.get(11)?,
        })
    }).map_err(|e| e.to_string())?
    .filter_map(|r| r.ok())
    .collect();

    Ok(words)
}

#[tauri::command]
pub fn is_favorite(word_id: i64, db: State<AppDb>) -> Result<bool, String> {
    let conn = db.0.lock().map_err(|e| e.to_string())?;

    let exists: bool = conn.query_row(
        "SELECT 1 FROM favorites WHERE word_id = ?1",
        params![word_id],
        |_| Ok(true),
    ).unwrap_or(false);

    Ok(exists)
}

#[tauri::command]
pub fn add_word(
    word: String,
    phonetic_us: Option<String>,
    phonetic_uk: Option<String>,
    definition: String,
    examples: Option<String>,
    collocations: Option<String>,
    etymology: Option<String>,
    difficulty: i32,
    db: State<AppDb>,
) -> Result<i64, String> {
    let conn = db.0.lock().map_err(|e| e.to_string())?;
    conn.execute(
        "INSERT INTO words (word, phonetic_us, phonetic_uk, definition, examples, collocations, etymology, difficulty, frequency, created_at, updated_at)
         VALUES (?1, ?2, ?3, ?4, ?5, ?6, ?7, ?8, 0, datetime('now'), datetime('now'))",
        params![word, phonetic_us, phonetic_uk, definition, examples, collocations, etymology, difficulty],
    ).map_err(|e| e.to_string())?;
    Ok(conn.last_insert_rowid())
}

#[tauri::command]
pub fn update_word(
    id: i64,
    word: String,
    phonetic_us: Option<String>,
    phonetic_uk: Option<String>,
    definition: String,
    examples: Option<String>,
    collocations: Option<String>,
    etymology: Option<String>,
    difficulty: i32,
    db: State<AppDb>,
) -> Result<(), String> {
    let conn = db.0.lock().map_err(|e| e.to_string())?;
    conn.execute(
        "UPDATE words SET word=?1, phonetic_us=?2, phonetic_uk=?3, definition=?4, examples=?5, collocations=?6, etymology=?7, difficulty=?8, updated_at=datetime('now') WHERE id=?9",
        params![word, phonetic_us, phonetic_uk, definition, examples, collocations, etymology, difficulty, id],
    ).map_err(|e| e.to_string())?;
    Ok(())
}

#[tauri::command]
pub fn delete_word(word_id: i64, db: State<AppDb>) -> Result<(), String> {
    let conn = db.0.lock().map_err(|e| e.to_string())?;
    conn.execute("DELETE FROM word_categories WHERE word_id = ?1", params![word_id]).ok();
    conn.execute("DELETE FROM favorites WHERE word_id = ?1", params![word_id]).ok();
    conn.execute("DELETE FROM history WHERE word_id = ?1", params![word_id]).ok();
    conn.execute("DELETE FROM words WHERE id = ?1", params![word_id]).map_err(|e| e.to_string())?;
    Ok(())
}
