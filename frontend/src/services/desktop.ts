import { invoke } from "@tauri-apps/api/core"

export interface DesktopSystemStatus {
  total_memory_mb: number
  used_memory_mb: number
  cpus: number
  os_name?: string | null
  gpu_label: string
}

export const isTauriDesktop = () => "__TAURI_INTERNALS__" in window

export async function getDesktopSystemStatus(): Promise<DesktopSystemStatus | null> {
  if (!isTauriDesktop()) {
    return null
  }

  return invoke<DesktopSystemStatus>("desktop_system_status")
}
