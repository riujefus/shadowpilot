use serde::Serialize;
use std::{
    net::{SocketAddr, TcpStream},
    path::PathBuf,
    process::{Child, Command, Stdio},
    sync::Mutex,
    time::Duration,
};
use sysinfo::System;
use tauri::{
    menu::{Menu, MenuItem},
    tray::{MouseButton, MouseButtonState, TrayIconBuilder, TrayIconEvent},
    AppHandle, Manager, WebviewWindow,
};

#[derive(Default)]
struct BackendProcessState {
    child: Mutex<Option<Child>>,
}

#[derive(Serialize)]
struct DesktopSystemStatus {
    total_memory_mb: u64,
    used_memory_mb: u64,
    cpus: usize,
    os_name: Option<String>,
    gpu_label: String,
}

#[tauri::command]
fn desktop_system_status() -> DesktopSystemStatus {
    let mut system = System::new_all();
    system.refresh_all();

    DesktopSystemStatus {
        total_memory_mb: system.total_memory() / 1024 / 1024,
        used_memory_mb: system.used_memory() / 1024 / 1024,
        cpus: system.cpus().len(),
        os_name: System::name(),
        gpu_label: "Local GPU / iGPU detection pending".to_string(),
    }
}

#[tauri::command]
fn show_main_window(window: WebviewWindow) -> Result<(), String> {
    window.show().map_err(|error| error.to_string())?;
    window.set_focus().map_err(|error| error.to_string())
}

#[tauri::command]
fn minimize_main_window(window: WebviewWindow) -> Result<(), String> {
    window.minimize().map_err(|error| error.to_string())
}

#[tauri::command]
fn toggle_maximize_main_window(window: WebviewWindow) -> Result<(), String> {
    if window.is_maximized().map_err(|error| error.to_string())? {
        window.unmaximize().map_err(|error| error.to_string())
    } else {
        window.maximize().map_err(|error| error.to_string())
    }
}

#[tauri::command]
fn close_to_tray(window: WebviewWindow) -> Result<(), String> {
    window.hide().map_err(|error| error.to_string())
}

fn build_tray(app: &AppHandle) -> tauri::Result<()> {
    let show = MenuItem::with_id(app, "show", "Show ShadowPilot", true, None::<&str>)?;
    let quit = MenuItem::with_id(app, "quit", "Quit", true, None::<&str>)?;
    let menu = Menu::with_items(app, &[&show, &quit])?;

    TrayIconBuilder::with_id("shadowpilot-tray")
        .tooltip("ShadowPilot AI Browser Workspace")
        .menu(&menu)
        .show_menu_on_left_click(false)
        .on_menu_event(|app, event| match event.id.as_ref() {
            "show" => {
                if let Some(window) = app.get_webview_window("main") {
                    let _ = window.show();
                    let _ = window.set_focus();
                }
            }
            "quit" => {
                app.exit(0);
            }
            _ => {}
        })
        .on_tray_icon_event(|tray, event| {
            if let TrayIconEvent::Click {
                button: MouseButton::Left,
                button_state: MouseButtonState::Up,
                ..
            } = event
            {
                if let Some(window) = tray.app_handle().get_webview_window("main") {
                    let _ = window.show();
                    let _ = window.set_focus();
                }
            }
        })
        .build(app)?;

    Ok(())
}

fn backend_is_reachable() -> bool {
    let addr: SocketAddr = "127.0.0.1:8000".parse().expect("valid socket addr");
    TcpStream::connect_timeout(&addr, Duration::from_millis(500)).is_ok()
}

fn start_backend_if_needed() -> Option<Child> {
    if backend_is_reachable() {
        return None;
    }

    let backend_dir: PathBuf = PathBuf::from(env!("CARGO_MANIFEST_DIR"))
        .join("..")
        .join("..")
        .join("backend");

    let python_path = backend_dir.join("venv").join("Scripts").join("python.exe");
    if !python_path.exists() {
        eprintln!(
            "ShadowPilot backend venv belum ada di {}",
            backend_dir.display()
        );
        return None;
    }

    match Command::new(python_path)
        .arg("main.py")
        .current_dir(&backend_dir)
        .stdout(Stdio::null())
        .stderr(Stdio::null())
        .spawn()
    {
        Ok(child) => Some(child),
        Err(error) => {
            eprintln!("Gagal menyalakan backend ShadowPilot: {error}");
            None
        }
    }
}

fn stop_managed_backend(app: &AppHandle) {
    if let Some(state) = app.try_state::<BackendProcessState>() {
        if let Ok(mut guard) = state.child.lock() {
            if let Some(child) = guard.as_mut() {
                let _ = child.kill();
                let _ = child.wait();
            }
            *guard = None;
        }
    }
}

pub fn run() {
    tauri::Builder::default()
        .plugin(tauri_plugin_opener::init())
        .plugin(tauri_plugin_notification::init())
        .plugin(tauri_plugin_autostart::init(
            tauri_plugin_autostart::MacosLauncher::LaunchAgent,
            Some(vec!["--background"]),
        ))
        .setup(|app| {
            let state = BackendProcessState::default();
            let managed_child = start_backend_if_needed();
            if let Ok(mut guard) = state.child.lock() {
                *guard = managed_child;
            }
            app.manage(state);
            build_tray(app.handle())?;
            Ok(())
        })
        .invoke_handler(tauri::generate_handler![
            desktop_system_status,
            show_main_window,
            minimize_main_window,
            toggle_maximize_main_window,
            close_to_tray
        ])
        .build(tauri::generate_context!())
        .expect("error while building ShadowPilot desktop app")
        .run(|app, event| {
            if matches!(event, tauri::RunEvent::Exit) {
                stop_managed_backend(app);
            }
        });
}
