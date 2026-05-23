import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/Card"
import { Button } from "@/components/ui/Button"
import { Brain, Download, Eye, RefreshCw, Trash2, Check, HardDrive, Cloud } from "lucide-react"
import { useState, useEffect } from "react"
import { useStore } from "@/store/useStore"

type DiscoveredModel = {
  name: string
  type: string
  family: string
  location?: string
  size?: number | string | null
  provider?: string
}

export function Models() {
  const [offlineModels, setOfflineModels] = useState<DiscoveredModel[]>([])
  const [onlineModels, setOnlineModels] = useState<DiscoveredModel[]>([])
  const [modelName, setModelName] = useState("")
  const [sourceMode, setSourceMode] = useState<"offline" | "online">("offline")
  const [error, setError] = useState<string | null>(null)
  const [isLoading, setIsLoading] = useState(false)
  const { activeVisionModel, activeReasoningModel, setActiveVisionModel, setActiveReasoningModel } = useStore()

  useEffect(() => {
    loadModels()
  }, [])

  const loadModels = async () => {
    setIsLoading(true)
    setError(null)
    try {
      const { apiService } = await import("@/services/api")
      const [discoveryRes, activeRes] = await Promise.all([
        apiService.discoverModels(),
        apiService.getActiveModels(),
      ])

      setOfflineModels(discoveryRes.data?.offline || [])
      setOnlineModels(discoveryRes.data?.online || [])
      if (activeRes.data?.vision) setActiveVisionModel(activeRes.data.vision)
      if (activeRes.data?.reasoning) setActiveReasoningModel(activeRes.data.reasoning)
    } catch (error) {
      console.error("Failed to load models:", error)
      setError("Tidak bisa scan model sekarang. Coba hidupkan backend dan refresh.")
    } finally {
      setIsLoading(false)
    }
  }

  const handlePullModel = async (modelName: string) => {
    try {
      const { apiService } = await import("@/services/api")
      await apiService.pullModel(modelName)
      setModelName("")
      await loadModels()
    } catch (error) {
      console.error("Failed to pull model:", error)
    }
  }

  const handleDeleteModel = async (modelName: string) => {
    try {
      const { apiService } = await import("@/services/api")
      await apiService.deleteModel(modelName)
      await loadModels()
    } catch (error) {
      console.error("Failed to delete model:", error)
    }
  }

  const handleOnlineSelect = async (selectedName: string) => {
    setModelName(selectedName)
    if (selectedName.includes("safetensors") || selectedName.includes("ckpt")) {
      setError("Model image online dipilih. Pastikan engine image kamu mengarah ke file/path model tersebut.")
      return
    }
    await handlePullModel(selectedName)
  }

  const handleSwitchModel = async (modelType: string, modelName: string) => {
    try {
      const { apiService } = await import("@/services/api")
      await apiService.switchModel(modelType, modelName)
      if (modelType === "vision") setActiveVisionModel(modelName)
      if (modelType === "reasoning") setActiveReasoningModel(modelName)
    } catch (error) {
      console.error("Failed to switch model:", error)
      setError(`Gagal switch ${modelType} model ke ${modelName}. Pastikan Ollama server berjalan.`)
    }
  }

  const activeList = sourceMode === "offline" ? offlineModels : onlineModels

  const formatSize = (size: DiscoveredModel["size"]) => {
    if (typeof size === "number") {
      return `${(size / 1024 / 1024 / 1024).toFixed(1)} GB`
    }
    return size || "-"
  }

  return (
    <div className="p-6 space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">Models</h1>
        <div className="flex items-center gap-2">
          <Button variant={sourceMode === "offline" ? "default" : "outline"} onClick={() => setSourceMode("offline")}>
            <HardDrive className="mr-2 h-4 w-4" />
            Offline
          </Button>
          <Button variant={sourceMode === "online" ? "default" : "outline"} onClick={() => setSourceMode("online")}>
            <Cloud className="mr-2 h-4 w-4" />
            Online
          </Button>
          <Button onClick={loadModels} disabled={isLoading}>
          <RefreshCw className="w-4 h-4 mr-2" />
          {isLoading ? "Scanning" : "Refresh"}
        </Button>
        </div>
      </div>

      {error && (
        <div className="rounded-md border border-amber-200 bg-amber-50 p-3 text-sm text-amber-900">
          {error}
        </div>
      )}

      {/* Active Models */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <Card>
          <CardHeader>
            <CardTitle className="text-sm">Active Vision Model</CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-lg font-medium">{activeVisionModel}</p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader>
            <CardTitle className="text-sm">Active Reasoning Model</CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-lg font-medium">{activeReasoningModel}</p>
          </CardContent>
        </Card>
      </div>

      {/* Available Models */}
      <Card>
        <CardHeader>
          <CardTitle>{sourceMode === "offline" ? "Detected Offline Models" : "Online Model Catalog"}</CardTitle>
        </CardHeader>
        <CardContent>
          {activeList.length === 0 ? (
            <p className="text-sm text-muted-foreground">No models available</p>
          ) : (
            <div className="space-y-2">
              {activeList.map((model) => {
                const name = model.name
                const canSwitchInAgent = model.type === "ollama" || model.provider === "ollama-registry"

                return (
                <div key={name} className="flex flex-col gap-3 p-3 border rounded-md xl:flex-row xl:items-center xl:justify-between">
                  <div className="min-w-0">
                    <div className="flex items-center gap-2">
                      <p className="truncate font-medium">{name}</p>
                      {(name === activeVisionModel || name === activeReasoningModel) && (
                        <Check className="h-4 w-4 shrink-0 text-green-500" />
                      )}
                    </div>
                    <p className="text-sm text-muted-foreground">{formatSize(model.size)}</p>
                    {(model.location || model.provider) && (
                      <p className="text-xs text-muted-foreground truncate">
                        {model.location ? `Path: ${model.location}` : `Provider: ${model.provider}`}
                      </p>
                    )}
                  </div>
                  <div className="flex flex-wrap items-center gap-2">
                    <Button
                      size="sm"
                      variant={name === activeVisionModel ? "default" : "outline"}
                      onClick={() => handleSwitchModel("vision", name)}
                      disabled={!canSwitchInAgent}
                    >
                      <Eye className="mr-2 h-4 w-4" />
                      Use Vision
                    </Button>
                    <Button
                      size="sm"
                      variant={name === activeReasoningModel ? "default" : "outline"}
                      onClick={() => handleSwitchModel("reasoning", name)}
                      disabled={!canSwitchInAgent}
                    >
                      <Brain className="mr-2 h-4 w-4" />
                      Use Reasoning
                    </Button>
                    {sourceMode === "offline" ? (
                      <Button size="sm" variant="destructive" onClick={() => handleDeleteModel(name)}>
                        <Trash2 className="w-4 h-4" />
                      </Button>
                    ) : (
                      <Button size="sm" variant="secondary" onClick={() => handleOnlineSelect(name)}>
                        <Download className="w-4 h-4 mr-2" />
                        Select
                      </Button>
                    )}
                  </div>
                </div>
              )})}
            </div>
          )}
        </CardContent>
      </Card>

      {/* Pull New Model */}
      <Card>
        <CardHeader>
          <CardTitle>Pull New Model</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="flex gap-2">
            <input
              type="text"
              value={modelName}
              onChange={(event) => setModelName(event.target.value)}
              placeholder="Enter model name (e.g., qwen2.5-vl)"
              className="flex-1 px-3 py-2 rounded-md border bg-background"
            />
            <Button onClick={() => modelName.trim() && handlePullModel(modelName.trim())}>
              <Download className="w-4 h-4 mr-2" />
              Pull
            </Button>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}
