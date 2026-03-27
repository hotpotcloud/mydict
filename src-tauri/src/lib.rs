mod db;

use db::{AppDb, init_db};
use std::sync::Mutex;
use tauri::Manager;

#[cfg_attr(mobile, tauri::mobile_entry_point)]
pub fn run() {
    tauri::Builder::default()
        .plugin(tauri_plugin_shell::init())
        .setup(|app| {
            let app_dir = app.path().app_data_dir().expect("Failed to get app data dir");
            std::fs::create_dir_all(&app_dir).expect("Failed to create app data dir");

            let db_path = app_dir.join("dict.db");
            let conn = rusqlite::Connection::open(&db_path).expect("Failed to open database");
            init_db(&conn).expect("Failed to initialize database");

            app.manage(AppDb(Mutex::new(conn)));

            Ok(())
        })
        .invoke_handler(tauri::generate_handler![
            db::search_word,
            db::get_word_suggestions,
            db::get_history,
            db::toggle_favorite,
            db::get_favorites,
            db::is_favorite,
            db::add_word,
            db::update_word,
            db::delete_word,
        ])
        .run(tauri::generate_context!())
        .expect("error while running tauri application");
}
