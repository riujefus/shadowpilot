import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/Card"
import { Button } from "@/components/ui/Button"
import { Camera, Download, Eye } from "lucide-react"
import { useState, useEffect } from "react"
import { useStore } from "@/store/useStore"

export function Screenshots() {
  const { screenshots, setScreenshots, selectedWorker } = useStore()
  const [selectedScreenshot, setSelectedScreenshot] = useState<any>(null)

  useEffect(() => {
    loadScreenshots()
  }, [selectedWorker])

  const loadScreenshots = async () => {
    try {
      const { apiService } = await import("@/services/api")
      const res = await apiService.listScreenshots(selectedWorker || undefined)
      if (res.data) setScreenshots(res.data)
    } catch (error) {
      console.error("Failed to load screenshots:", error)
    }
  }

  const handleTakeScreenshot = async () => {
    if (!selectedWorker) return
    try {
      const { apiService } = await import("@/services/api")
      await apiService.takeScreenshot({
        worker_id: selectedWorker,
        platform: "generic"
      })
      loadScreenshots()
    } catch (error) {
      console.error("Failed to take screenshot:", error)
    }
  }

  return (
    <div className="p-6 space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">Screenshots</h1>
        <Button onClick={handleTakeScreenshot} disabled={!selectedWorker}>
          <Camera className="w-4 h-4 mr-2" />
          Take Screenshot
        </Button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Screenshot Gallery */}
        <div className="lg:col-span-2">
          <Card>
            <CardHeader>
              <CardTitle>Gallery</CardTitle>
            </CardHeader>
            <CardContent>
              {screenshots.length === 0 ? (
                <p className="text-sm text-muted-foreground">No screenshots captured</p>
              ) : (
                <div className="grid grid-cols-3 gap-4">
                  {screenshots.map((screenshot) => (
                    <div
                      key={screenshot.id}
                      className={`cursor-pointer border rounded-md overflow-hidden ${
                        selectedScreenshot?.id === screenshot.id ? "ring-2 ring-primary" : ""
                      }`}
                      onClick={() => setSelectedScreenshot(screenshot)}
                    >
                      <div className="aspect-video bg-muted flex items-center justify-center">
                        <Eye className="w-8 h-8 text-muted-foreground" />
                      </div>
                      <div className="p-2">
                        <p className="text-xs truncate">{screenshot.file_path}</p>
                        <p className="text-xs text-muted-foreground">
                          {new Date(screenshot.timestamp).toLocaleString()}
                        </p>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </CardContent>
          </Card>
        </div>

        {/* Screenshot Details */}
        <div>
          <Card>
            <CardHeader>
              <CardTitle>Details</CardTitle>
            </CardHeader>
            <CardContent>
              {selectedScreenshot ? (
                <div className="space-y-4">
                  <div className="aspect-video bg-muted rounded-md flex items-center justify-center">
                    <Eye className="w-12 h-12 text-muted-foreground" />
                  </div>
                  <div>
                    <p className="text-sm font-medium">File Path</p>
                    <p className="text-sm text-muted-foreground">{selectedScreenshot.file_path}</p>
                  </div>
                  <div>
                    <p className="text-sm font-medium">Worker</p>
                    <p className="text-sm text-muted-foreground">{selectedScreenshot.worker_id}</p>
                  </div>
                  <div>
                    <p className="text-sm font-medium">Platform</p>
                    <p className="text-sm text-muted-foreground">{selectedScreenshot.platform}</p>
                  </div>
                  <div>
                    <p className="text-sm font-medium">AI Summary</p>
                    <p className="text-sm text-muted-foreground">{selectedScreenshot.ai_summary || "No analysis"}</p>
                  </div>
                  <div className="flex gap-2">
                    <Button size="sm" variant="outline" className="flex-1">
                      <Download className="w-4 h-4 mr-2" />
                      Download
                    </Button>
                  </div>
                </div>
              ) : (
                <p className="text-sm text-muted-foreground">Select a screenshot to view details</p>
              )}
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  )
}
