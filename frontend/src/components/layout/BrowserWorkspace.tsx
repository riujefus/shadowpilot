import { Card } from "@/components/ui/Card"
import { Button } from "@/components/ui/Button"
import { RefreshCw, ArrowLeft, ArrowRight, ZoomIn, Camera, Plus, X, Globe2 } from "lucide-react"
import { useEffect, useState } from "react"
import { apiService } from "@/services/api"
import axios from "axios"
import { useStore } from "@/store/useStore"

interface BrowserTab {
  id: string
  title: string
  url: string
  platform: string
  workerId: string | null
}

export function BrowserWorkspace() {
  const { workers, selectedWorker, setSelectedWorker } = useStore()
  const [tabs, setTabs] = useState<BrowserTab[]>([
    { id: "1", title: "New Tab", url: "", platform: "generic", workerId: null }
  ])
  const [activeTab, setActiveTab] = useState("1")
  const [url, setUrl] = useState("")
  const [liveScreenshot, setLiveScreenshot] = useState<string | null>(null)
  const [isLoading, setIsLoading] = useState(false)
  const [browserError, setBrowserError] = useState<string | null>(null)

  useEffect(() => {
    if (!selectedWorker && workers.length > 0) {
      setSelectedWorker(workers[0].worker_id)
    }
  }, [selectedWorker, workers, setSelectedWorker])

  const handleNavigate = async () => {
    const active = tabs.find((tab) => tab.id === activeTab)
    const workerForTab = active?.workerId ?? selectedWorker
    if (!workerForTab) {
      setBrowserError("Pilih worker dulu di Control Center sebelum membuka browser.")
      return
    }

    const nextUrl = url.trim()
    if (nextUrl) {
      const withScheme = /^https?:\/\//.test(nextUrl) ? nextUrl : `https://${nextUrl}`
      let normalizedUrl = withScheme
      try {
        const parsed = new URL(withScheme)
        const host = parsed.hostname.toLowerCase()
        if (host === "facebook.com" || host === "www.facebook.com" || host === "web.facebook.com") {
          parsed.hostname = "m.facebook.com"
          normalizedUrl = parsed.toString()
        }
      } catch {
        normalizedUrl = withScheme
      }
      setIsLoading(true)
      setBrowserError(null)
      try {
        await apiService.navigateBrowser(normalizedUrl, workerForTab)
        const screenshot = await apiService.getLiveScreenshot(workerForTab)
        setLiveScreenshot(screenshot.data.data_url)
        setTabs(prevTabs => prevTabs.map(tab =>
          tab.id === activeTab
            ? {
                ...tab,
                url: normalizedUrl,
                title: normalizedUrl.replace(/^https?:\/\//, ""),
                workerId: workerForTab
              }
            : tab
        ))
        setUrl(normalizedUrl)
      } catch (error) {
        console.error("Navigation failed:", error)
        const detail = axios.isAxiosError(error)
          ? (error.response?.data?.detail || error.message)
          : "Unknown error"
        setBrowserError(`Navigasi gagal: ${detail}`)
      } finally {
        setIsLoading(false)
      }
    }
  }

  const refreshScreenshot = async () => {
    const active = tabs.find((tab) => tab.id === activeTab)
    const workerForTab = active?.workerId ?? selectedWorker
    if (!workerForTab) {
      setBrowserError("Pilih worker dulu di Control Center sebelum mengambil screenshot.")
      return
    }

    setIsLoading(true)
    setBrowserError(null)
    try {
      const screenshot = await apiService.getLiveScreenshot(workerForTab)
      setLiveScreenshot(screenshot.data.data_url)
    } catch (error) {
      console.error("Screenshot refresh failed:", error)
      setBrowserError("Tidak bisa mengambil screenshot live. Pastikan browser worker sudah dimulai.")
    } finally {
      setIsLoading(false)
    }
  }

  const handleAddTab = () => {
    const newTab = {
      id: String(tabs.length + 1),
      title: "New Tab",
      url: "",
      platform: "generic",
      workerId: selectedWorker
    }
    setTabs([...tabs, newTab])
    setActiveTab(newTab.id)
  }

  const handleTabWorkerChange = (tabId: string, workerId: string) => {
    setTabs((prevTabs) =>
      prevTabs.map((tab) => (tab.id === tabId ? { ...tab, workerId } : tab))
    )
    setSelectedWorker(workerId)
    setLiveScreenshot(null)
    setBrowserError(null)
  }

  const handleRemoveTab = (tabId: string) => {
    if (tabs.length > 1) {
      const newTabs = tabs.filter(tab => tab.id !== tabId)
      setTabs(newTabs)
      if (activeTab === tabId) {
        setActiveTab(newTabs[0].id)
      }
    }
  }

  const activeTabData = tabs.find(tab => tab.id === activeTab)

  return (
    <section className="flex min-w-0 flex-1 flex-col bg-slate-50">
      <div className="flex h-11 items-center gap-2 overflow-x-auto border-b bg-muted/40 px-2">
        {tabs.map(tab => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id)}
            className={`
              flex max-w-56 shrink-0 items-center gap-2 rounded-md px-3 py-1.5 text-sm
              ${activeTab === tab.id 
                ? "bg-background border shadow-sm" 
                : "hover:bg-background/50"
              }
            `}
          >
            <Globe2 className="h-3.5 w-3.5 shrink-0 text-muted-foreground" />
                    <span className="truncate">
                      {tab.title}
                      {tab.workerId ? ` • ${tab.workerId}` : ""}
                    </span>
            {tabs.length > 1 && (
              <span
                onClick={(e) => {
                  e.stopPropagation()
                  handleRemoveTab(tab.id)
                }}
                className="rounded-sm p-0.5 hover:text-destructive"
              >
                <X className="h-3.5 w-3.5" />
              </span>
            )}
          </button>
        ))}
        <Button variant="ghost" size="icon" onClick={handleAddTab} aria-label="Add tab">
          <Plus className="h-4 w-4" />
        </Button>
      </div>

      <div className="flex items-center gap-2 border-b bg-background p-2">
        <div className="flex gap-1">
          <Button variant="ghost" size="icon">
            <ArrowLeft className="h-4 w-4" />
          </Button>
          <Button variant="ghost" size="icon">
            <ArrowRight className="h-4 w-4" />
          </Button>
          <Button variant="ghost" size="icon" onClick={refreshScreenshot}>
            <RefreshCw className="h-4 w-4" />
          </Button>
        </div>
        
        <input
          type="text"
          value={url || activeTabData?.url || ""}
          onChange={(e) => setUrl(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && handleNavigate()}
          placeholder="Enter URL..."
          className="h-9 min-w-0 flex-1 rounded-md border bg-muted/30 px-3 text-sm outline-none transition focus:border-primary focus:bg-background focus:ring-2 focus:ring-primary/20"
        />
        <Button size="sm" onClick={handleNavigate} disabled={!url.trim() || isLoading}>
          Go
        </Button>
        <select
          className="h-9 rounded-md border bg-background px-2 text-sm"
          value={activeTabData?.workerId ?? ""}
          onChange={(e) => handleTabWorkerChange(activeTab, e.target.value)}
        >
          <option value="" disabled>
            Pilih worker tab
          </option>
          {workers.map((worker) => (
            <option key={worker.worker_id} value={worker.worker_id}>
              {worker.name} ({worker.worker_id})
            </option>
          ))}
        </select>
        
        <Button variant="ghost" size="icon">
          <ZoomIn className="h-4 w-4" />
        </Button>
        <Button variant="ghost" size="icon" onClick={refreshScreenshot}>
          <Camera className="h-4 w-4" />
        </Button>
      </div>

      <div className="min-h-0 flex-1 p-4">
        <Card className="flex h-full items-center justify-center overflow-hidden rounded-md border-dashed bg-background">
          {liveScreenshot ? (
            <img
              src={liveScreenshot}
              alt="Live Playwright browser"
              className="h-full w-full object-contain"
            />
          ) : (
            <div className="px-6 text-center text-muted-foreground">
              <Globe2 className="mx-auto mb-3 h-8 w-8 text-primary" />
              <p className="mb-2 text-lg font-medium text-foreground">Embedded Browser Workspace</p>
              <p className="max-w-sm text-sm">
                {isLoading
                  ? "Connecting to local Playwright browser..."
                  : activeTabData?.url
                    ? `Ready: ${activeTabData.url}`
                    : selectedWorker
                      ? "Enter a URL to render the local Playwright browser inside the desktop UI."
                      : "Select or create a worker in Control Center first."}
              </p>
              {browserError && <p className="mt-3 text-sm text-destructive">{browserError}</p>}
            </div>
          )}
        </Card>
      </div>
    </section>
  )
}
