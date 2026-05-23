import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/Card"
import { Button } from "@/components/ui/Button"
import { Play, Pause, Square, Plus, Trash2 } from "lucide-react"
import { useStore } from "@/store/useStore"
import { useEffect, useState } from "react"

export function Control() {
  const { workers, setWorkers, selectedWorker, setSelectedWorker, botStatus, setBotStatus } = useStore()
  const [isGlobalLoading, setIsGlobalLoading] = useState(false)

  const socialPresets = [
    { worker_id: "fb_worker", name: "Facebook Worker", platform: "facebook" },
    { worker_id: "ig_worker", name: "Instagram Worker", platform: "instagram" },
    { worker_id: "tiktok_worker", name: "TikTok Worker", platform: "tiktok" },
  ]

  useEffect(() => {
    const loadWorkers = async () => {
      try {
        const { apiService } = await import("@/services/api")
        const res = await apiService.getWorkersStatus()
        if (res.data) {
          setWorkers(res.data)
          if (!selectedWorker && res.data.length > 0) {
            setSelectedWorker(res.data[0].worker_id)
          }
        }
      } catch (error) {
        console.error("Failed to load workers:", error)
      }
    }
    loadWorkers()
  }, [setWorkers, selectedWorker, setSelectedWorker])

  const handleCreateWorker = async () => {
    const workerId = `worker-${Date.now()}`
    try {
      const { apiService } = await import("@/services/api")
      await apiService.createWorker({
        worker_id: workerId,
        name: `Worker ${workers.length + 1}`,
        platform: "generic"
      })
      setSelectedWorker(workerId)
      // Refresh workers list
      const res = await apiService.getWorkersStatus()
      if (res.data) setWorkers(res.data)
    } catch (error) {
      console.error("Failed to create worker:", error)
    }
  }

  const handleCreateSocialPresets = async () => {
    try {
      const { apiService } = await import("@/services/api")
      const existingIds = new Set(workers.map((worker) => worker.worker_id))

      for (const preset of socialPresets) {
        if (existingIds.has(preset.worker_id)) continue
        await apiService.createWorker(preset)
      }

      const res = await apiService.getWorkersStatus()
      if (res.data) {
        setWorkers(res.data)
        if (!selectedWorker && res.data.length > 0) {
          setSelectedWorker(res.data[0].worker_id)
        }
      }
    } catch (error) {
      console.error("Failed to create social preset workers:", error)
    }
  }

  const handleDeleteWorker = async (workerId: string) => {
    try {
      const { apiService } = await import("@/services/api")
      await apiService.deleteWorker(workerId)
      const res = await apiService.getWorkersStatus()
      if (res.data) {
        setWorkers(res.data)
        if (selectedWorker === workerId) {
          setSelectedWorker(res.data.length > 0 ? res.data[0].worker_id : null)
        }
      }
    } catch (error) {
      console.error("Failed to delete worker:", error)
    }
  }

  const handleWorkerAction = async (workerId: string, action: "pause" | "resume" | "stop") => {
    try {
      const { apiService } = await import("@/services/api")
      if (action === "pause") await apiService.pauseWorker(workerId)
      if (action === "resume") await apiService.resumeWorker(workerId)
      if (action === "stop") await apiService.stopWorker(workerId)
      const res = await apiService.getWorkersStatus()
      if (res.data) setWorkers(res.data)
    } catch (error) {
      console.error("Failed to perform worker action:", error)
    }
  }

  const handleGlobalAction = async (action: "start" | "pause" | "stop") => {
    try {
      setIsGlobalLoading(true)
      const { apiService } = await import("@/services/api")
      if (action === "start") {
        await apiService.startBot()
        setBotStatus("running")
      }
      if (action === "pause") {
        await apiService.pauseBot()
        setBotStatus("paused")
      }
      if (action === "stop") {
        await apiService.stopBot()
        setBotStatus("stopped")
      }
    } catch (error) {
      console.error("Failed global action:", error)
    } finally {
      setIsGlobalLoading(false)
    }
  }

  return (
    <div className="p-6 space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">Control Center</h1>
        <div className="flex items-center gap-2">
          <Button variant="secondary" onClick={handleCreateSocialPresets}>
            Buat Preset Sosial
          </Button>
          <Button onClick={handleCreateWorker}>
            <Plus className="w-4 h-4 mr-2" />
            Add Worker
          </Button>
        </div>
      </div>

      {/* Global Controls */}
      <Card>
        <CardHeader>
          <CardTitle>Global Controls</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="flex gap-2">
            <Button onClick={() => handleGlobalAction("start")} disabled={botStatus === "running" || isGlobalLoading}>
              <Play className="w-4 h-4 mr-2" />
              Start All
            </Button>
            <Button onClick={() => handleGlobalAction("pause")} variant="secondary" disabled={botStatus !== "running" || isGlobalLoading}>
              <Pause className="w-4 h-4 mr-2" />
              Pause All
            </Button>
            <Button onClick={() => handleGlobalAction("stop")} variant="destructive" disabled={botStatus === "stopped" || isGlobalLoading}>
              <Square className="w-4 h-4 mr-2" />
              Stop All
            </Button>
          </div>
        </CardContent>
      </Card>

      {/* Workers List */}
      <Card>
        <CardHeader>
          <CardTitle>Workers</CardTitle>
        </CardHeader>
        <CardContent>
          {workers.length === 0 ? (
            <p className="text-sm text-muted-foreground">No workers configured. Add a worker to get started.</p>
          ) : (
            <div className="space-y-3">
              {workers.map((worker) => (
                <div key={worker.worker_id} className={`flex items-center justify-between p-4 border rounded-md ${selectedWorker === worker.worker_id ? "ring-2 ring-primary" : ""}`}>
                  <div className="flex-1">
                    <p className="font-medium">{worker.name}</p>
                    <p className="text-sm text-muted-foreground">{worker.platform}</p>
                    <p className="text-xs text-muted-foreground">{worker.worker_id}</p>
                  </div>
                  <div className="flex items-center gap-2">
                    <Button
                      size="sm"
                      variant={selectedWorker === worker.worker_id ? "default" : "outline"}
                      onClick={() => setSelectedWorker(worker.worker_id)}
                    >
                      {selectedWorker === worker.worker_id ? "Selected" : "Use"}
                    </Button>
                    <span className={`px-2 py-1 rounded-full text-xs ${
                      worker.status === "running" ? "bg-green-100 text-green-800" :
                      worker.status === "paused" ? "bg-yellow-100 text-yellow-800" :
                      "bg-gray-100 text-gray-800"
                    }`}>
                      {worker.status}
                    </span>
                    {worker.status === "running" && (
                      <Button size="sm" variant="secondary" onClick={() => handleWorkerAction(worker.worker_id, "pause")}>
                        <Pause className="w-4 h-4" />
                      </Button>
                    )}
                    {worker.status === "paused" && (
                      <Button size="sm" onClick={() => handleWorkerAction(worker.worker_id, "resume")}>
                        <Play className="w-4 h-4" />
                      </Button>
                    )}
                    <Button size="sm" variant="destructive" onClick={() => handleDeleteWorker(worker.worker_id)}>
                      <Trash2 className="w-4 h-4" />
                    </Button>
                  </div>
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  )
}
