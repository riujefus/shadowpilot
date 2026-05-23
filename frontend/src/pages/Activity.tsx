import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/Card"
import { Button } from "@/components/ui/Button"
import { Activity as ActivityIcon, RefreshCw } from "lucide-react"
import { useEffect } from "react"
import { useStore } from "@/store/useStore"

export function Activity() {
  const { activities, setActivities } = useStore()

  useEffect(() => {
    loadActivities()
    const interval = setInterval(loadActivities, 5000)
    return () => clearInterval(interval)
  }, [])

  const loadActivities = async () => {
    try {
      const { apiService } = await import("@/services/api")
      const res = await apiService.getActivities()
      if (res.data) setActivities(res.data)
    } catch (error) {
      console.error("Failed to load activities:", error)
    }
  }

  return (
    <div className="p-6 space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">Activity Feed</h1>
        <Button onClick={loadActivities}>
          <RefreshCw className="w-4 h-4 mr-2" />
          Refresh
        </Button>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Recent Activities</CardTitle>
        </CardHeader>
        <CardContent>
          {activities.length === 0 ? (
            <p className="text-sm text-muted-foreground">No activities recorded</p>
          ) : (
            <div className="space-y-2">
              {activities.map((activity) => (
                <div key={activity.id} className="flex items-start gap-3 p-3 border rounded-md">
                  <ActivityIcon className="w-5 h-5 text-muted-foreground mt-0.5" />
                  <div className="flex-1">
                    <div className="flex items-center gap-2">
                      <span className="font-medium">{activity.action}</span>
                      <span className={`px-2 py-0.5 rounded-full text-xs ${
                        activity.result === "success" ? "bg-green-100 text-green-800" :
                        activity.result === "failed" ? "bg-red-100 text-red-800" :
                        "bg-gray-100 text-gray-800"
                      }`}>
                        {activity.result}
                      </span>
                    </div>
                    <p className="text-sm text-muted-foreground">
                      Worker: {activity.worker_id} | Platform: {activity.platform}
                    </p>
                    <p className="text-xs text-muted-foreground">
                      {new Date(activity.timestamp).toLocaleString()}
                    </p>
                    {activity.details && (
                      <p className="text-sm text-muted-foreground mt-1">{activity.details}</p>
                    )}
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
