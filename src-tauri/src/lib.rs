mod db;

use db::{AppDb, init_db};
use std::sync::Mutex;
use tauri::Manager;
use tauri_plugin_autostart::MacosLauncher;

#[cfg_attr(mobile, tauri::mobile_entry_point)]
pub fn run() {
    tauri::Builder::default()
        .plugin(tauri_plugin_shell::init())
        .plugin(tauri_plugin_autostart::init(
            MacosLauncher::LaunchAgent,
            None,
        ))
        .setup(|app| {
            let app_dir = app.path().app_data_dir().expect("Failed to get app data dir");
            std::fs::create_dir_all(&app_dir).expect("Failed to create app data dir");

            let db_path = app_dir.join("dict.db");

            // If database doesn't exist, copy from bundled resources
            if !db_path.exists() {
                let resource_path = app.path().resolve("resources/dict.db", tauri::path::BaseDirectory::Resource)
                    .expect("Failed to resolve resource path");
                if resource_path.exists() {
                    std::fs::copy(&resource_path, &db_path)
                        .expect("Failed to copy database from resources");
                }
            }

            let conn = rusqlite::Connection::open(&db_path).expect("Failed to open database");

            // Only init empty tables if database was just created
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
