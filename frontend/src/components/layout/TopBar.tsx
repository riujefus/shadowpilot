import { Button } from "@/components/ui/Button"
import { Play, Pause, Square, Cpu, Activity, PanelLeft, Sparkles } from "lucide-react"
import { useStore } from "@/store/useStore"
import { cn } from "@/utils/cn"
import { useEffect, useState } from "react"
import { getDesktopSystemStatus, type DesktopSystemStatus } from "@/services/desktop"

export function TopBar() {
  const { botStatus, setBotStatus, sidebarOpen, setSidebarOpen, activeVisionModel, activeReasoningModel } = useStore()
  const [systemStatus, setSystemStatus] = useState<DesktopSystemStatus | null>(null)

  useEffect(() => {
    getDesktopSystemStatus()
      .then(setSystemStatus)
      .catch((error) => console.debug("Desktop status unavailable:", error))

    const loadBotStatus = async () => {
      try {
        const { apiService } = await import("@/services/api")
        const statusRes = await apiService.getStatus()
        const current = statusRes.data?.status
        if (current === "running" || current === "stopped") {
          setBotStatus(current)
        }
      } catch (error) {
        console.debug("Backend status unavailable:", error)
      }
    }

    loadBotStatus()
  }, [setBotStatus])

  const handleStart = async () => {
    try {
      const { apiService } = await import("@/services/api")
      await apiService.startBot()
      setBotStatus("running")
    } catch (error) {
      console.error("Failed to start bot:", error)
    }
  }

  const handlePause = async () => {
    try {
      const { apiService } = await import("@/services/api")
      await apiService.pauseBot()
      setBotStatus("paused")
    } catch (error) {
      console.error("Failed to pause bot:", error)
    }
  }

  const handleResume = async () => {
    try {
      const { apiService } = await import("@/services/api")
      await apiService.resumeBot()
      setBotStatus("running")
    } catch (error) {
      console.error("Failed to resume bot:", error)
    }
  }

  const handleStop = async () => {
    try {
      const { apiService } = await import("@/services/api")
      await apiService.stopBot()
      setBotStatus("stopped")
    } catch (error) {
      console.error("Failed to stop bot:", error)
    }
  }

  return (
    <div className="h-16 shrink-0 border-b bg-background/95 px-3 backdrop-blur supports-[backdrop-filter]:bg-background/80 sm:px-4">
      <div className="flex h-full items-center justify-between gap-3">
        <div className="flex min-w-0 items-center gap-3">
          <Button
            variant="ghost"
            size="icon"
            className="lg:hidden"
            onClick={() => setSidebarOpen(!sidebarOpen)}
            aria-label="Toggle navigation"
          >
            <PanelLeft className="h-4 w-4" />
          </Button>

          <div className="flex min-w-0 items-center gap-2">
            <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-md bg-primary text-primary-foreground">
              <Sparkles className="h-4 w-4" />
            </div>
            <div className="min-w-0">
              <h1 className="truncate text-lg font-semibold leading-tight text-foreground">ShadowPilot</h1>
              <p className="hidden text-xs text-muted-foreground sm:block">Autonomous browser operations</p>
            </div>
          </div>
        
          <div className="hidden items-center gap-4 pl-2 text-sm text-muted-foreground md:flex">
            <div className="flex items-center gap-2">
              <span
                className={cn(
                  "h-2.5 w-2.5 rounded-full",
                  botStatus === "running" && "bg-emerald-500",
                  botStatus === "paused" && "bg-amber-500",
                  (botStatus === "idle" || botStatus === "stopped") && "bg-slate-400"
                )}
              />
              <Activity className="h-4 w-4" />
              <span className="capitalize">{botStatus}</span>
            </div>

            <div className="hidden items-center gap-2 xl:flex">
              <Cpu className="h-4 w-4" />
              <span className="truncate">Vision: {activeVisionModel}</span>
              <span className="text-border">/</span>
              <span className="truncate">Reasoning: {activeReasoningModel}</span>
            </div>

            {systemStatus && (
              <div className="hidden items-center gap-2 2xl:flex">
                <span>{systemStatus.cpus} CPU</span>
                <span className="text-border">/</span>
                <span>{Math.round(systemStatus.used_memory_mb / 1024)}GB RAM</span>
                <span className="text-border">/</span>
                <span>{systemStatus.gpu_label}</span>
              </div>
            )}
          </div>
        </div>

        <div className="flex shrink-0 items-center gap-2">
          {botStatus === "idle" || botStatus === "stopped" ? (
            <Button onClick={handleStart} size="sm">
              <Play className="mr-2 h-4 w-4" />
              Start
            </Button>
          ) : botStatus === "running" ? (
            <>
              <Button onClick={handlePause} size="sm" variant="secondary">
                <Pause className="mr-2 h-4 w-4" />
                Pause
              </Button>
              <Button onClick={handleStop} size="sm" variant="destructive">
                <Square className="mr-2 h-4 w-4" />
                Stop
              </Button>
            </>
          ) : (
            <>
              <Button onClick={handleResume} size="sm">
                <Play className="mr-2 h-4 w-4" />
                Resume
              </Button>
              <Button onClick={handleStop} size="sm" variant="destructive">
                <Square className="mr-2 h-4 w-4" />
                Stop
              </Button>
            </>
          )}
        </div>
      </div>
    </div>
  )
}
