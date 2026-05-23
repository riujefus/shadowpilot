import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/Card"
import { Button } from "@/components/ui/Button"
import { Bot, Cpu, Activity, Image as ImageIcon, Plus, AlertCircle, CheckCircle2, Clock3 } from "lucide-react"
import { useStore } from "@/store/useStore"
import { useEffect, useMemo, useState } from "react"

export function Dashboard() {
  const { workers, selectedWorker, setSelectedWorker, setWorkers, activities, setActivities, screenshots, setScreenshots, botStatus } = useStore()
  const [isLoading, setIsLoading] = useState(true)
  const [loadError, setLoadError] = useState<string | null>(null)

  useEffect(() => {
    const loadData = async () => {
      try {
        setLoadError(null)
        const { apiService } = await import("@/services/api")
        const [workersRes, activitiesRes, screenshotsRes] = await Promise.all([
          apiService.getWorkersStatus(),
          apiService.getActivities(),
          apiService.listScreenshots()
        ])
        
        if (workersRes.data) setWorkers(workersRes.data)
        if (!selectedWorker && workersRes.data?.length > 0) {
          setSelectedWorker(workersRes.data[0].worker_id)
        }
        if (activitiesRes.data) setActivities(activitiesRes.data)
        if (screenshotsRes.data) setScreenshots(screenshotsRes.data)
      } catch (error) {
        console.error("Failed to load dashboard data:", error)
        setLoadError("Backend belum merespons. Data lokal tetap ditampilkan.")
      } finally {
        setIsLoading(false)
      }
    }
    
    loadData()
  }, [setWorkers, setActivities, setScreenshots, selectedWorker, setSelectedWorker])

  const runningWorkers = useMemo(
    () => workers.filter((worker) => worker.status === "running").length,
    [workers]
  )
  const latestActivities = activities.slice(0, 5)

  return (
    <div className="min-w-0 space-y-6 p-4 sm:p-6">
      <div className="flex flex-col gap-4 sm:flex-row sm:items-start sm:justify-between">
        <div>
          <h1 className="text-2xl font-semibold">Dashboard</h1>
          <p className="mt-1 text-sm text-muted-foreground">
            Monitor workers, model readiness, and recent automation activity.
          </p>
        </div>
        <Button className="w-full sm:w-auto">
          <Plus className="mr-2 h-4 w-4" />
          New Worker
        </Button>
      </div>

      {loadError && (
        <div className="flex items-start gap-2 rounded-md border border-amber-200 bg-amber-50 p-3 text-sm text-amber-900">
          <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" />
          <span>{loadError}</span>
        </div>
      )}

      <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 2xl:grid-cols-4">
        <Card className="rounded-md">
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Active Workers</CardTitle>
            <Bot className="h-4 w-4 text-primary" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-semibold">{runningWorkers}</div>
            <p className="text-xs text-muted-foreground">{workers.length} total configured</p>
          </CardContent>
        </Card>

        <Card className="rounded-md">
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Activities</CardTitle>
            <Activity className="h-4 w-4 text-emerald-600" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-semibold">{activities.length}</div>
            <p className="text-xs text-muted-foreground">Last 24 hours</p>
          </CardContent>
        </Card>

        <Card className="rounded-md">
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Screenshots</CardTitle>
            <ImageIcon className="h-4 w-4 text-cyan-600" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-semibold">{screenshots.length}</div>
            <p className="text-xs text-muted-foreground">Captured</p>
          </CardContent>
        </Card>

        <Card className="rounded-md">
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">System Status</CardTitle>
            <Cpu className="h-4 w-4 text-violet-600" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-semibold capitalize">{botStatus}</div>
            <p className="text-xs text-muted-foreground">{isLoading ? "Syncing..." : "Ready for commands"}</p>
          </CardContent>
        </Card>
      </div>

      <Card className="rounded-md">
        <CardHeader>
          <div className="flex items-center justify-between gap-3">
            <CardTitle className="text-base">Workers</CardTitle>
            <span className="rounded-full bg-muted px-2 py-1 text-xs text-muted-foreground">
              {workers.length} total
            </span>
          </div>
        </CardHeader>
        <CardContent>
          {workers.length === 0 ? (
            <div className="rounded-md border border-dashed p-6 text-center">
              <Bot className="mx-auto mb-3 h-8 w-8 text-muted-foreground" />
              <p className="font-medium">No workers configured</p>
              <p className="mt-1 text-sm text-muted-foreground">Create a worker to start guided browser automation.</p>
            </div>
          ) : (
            <div className="space-y-2">
              {workers.map((worker) => (
                <div
                  key={worker.worker_id}
                  onClick={() => setSelectedWorker(worker.worker_id)}
                  className={`flex cursor-pointer items-center justify-between gap-3 rounded-md border p-3 ${selectedWorker === worker.worker_id ? "ring-2 ring-primary" : ""}`}
                >
                  <div className="min-w-0">
                    <p className="font-medium">{worker.name}</p>
                    <p className="text-sm text-muted-foreground">{worker.platform}</p>
                  </div>
                  <span className={`inline-flex shrink-0 items-center gap-1.5 rounded-full px-2 py-1 text-xs ${
                      worker.status === "running" ? "bg-emerald-100 text-emerald-800" :
                      worker.status === "paused" ? "bg-amber-100 text-amber-800" :
                      "bg-slate-100 text-slate-800"
                    }`}>
                      {worker.status === "running" ? <CheckCircle2 className="h-3 w-3" /> : <Clock3 className="h-3 w-3" />}
                      {worker.status}
                  </span>
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>

      <Card className="rounded-md">
        <CardHeader>
          <CardTitle className="text-base">Recent Activity</CardTitle>
        </CardHeader>
        <CardContent>
          {latestActivities.length === 0 ? (
            <p className="text-sm text-muted-foreground">No activity recorded yet.</p>
          ) : (
            <div className="space-y-3">
              {latestActivities.map((activity) => (
                <div key={activity.id} className="grid grid-cols-[auto_1fr] gap-3">
                  <div className="mt-1 h-2 w-2 rounded-full bg-primary" />
                  <div className="min-w-0">
                    <p className="truncate text-sm font-medium">{activity.action}</p>
                    <p className="truncate text-xs text-muted-foreground">{activity.result}</p>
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
