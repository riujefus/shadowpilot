import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/Card"
import { Button } from "@/components/ui/Button"
import { Save, RotateCcw } from "lucide-react"
import { useState } from "react"

export function Settings() {
  const [settings, setSettings] = useState({
    browserHeadless: false,
    browserTimeout: 30000,
    screenshotInterval: 5000,
    aiTemperature: 0.7,
    aiMaxTokens: 2048,
    maxWorkers: 5,
  })

  const handleSave = async () => {
    try {
      const { apiService } = await import("@/services/api")
      for (const [key, value] of Object.entries(settings)) {
        await apiService.storeSetting({ key, value: String(value), category: "general" })
      }
      alert("Settings saved successfully")
    } catch (error) {
      console.error("Failed to save settings:", error)
    }
  }

  const handleReset = () => {
    setSettings({
      browserHeadless: false,
      browserTimeout: 30000,
      screenshotInterval: 5000,
      aiTemperature: 0.7,
      aiMaxTokens: 2048,
      maxWorkers: 5,
    })
  }

  return (
    <div className="p-6 space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">Settings</h1>
        <div className="flex gap-2">
          <Button variant="outline" onClick={handleReset}>
            <RotateCcw className="w-4 h-4 mr-2" />
            Reset
          </Button>
          <Button onClick={handleSave}>
            <Save className="w-4 h-4 mr-2" />
            Save
          </Button>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Browser Settings */}
        <Card>
          <CardHeader>
            <CardTitle>Browser Settings</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div>
              <label className="text-sm font-medium mb-2 block">Headless Mode</label>
              <select
                value={settings.browserHeadless.toString()}
                onChange={(e) => setSettings({ ...settings, browserHeadless: e.target.value === "true" })}
                className="w-full px-3 py-2 rounded-md border bg-background"
              >
                <option value="false">Visible</option>
                <option value="true">Headless</option>
              </select>
            </div>
            <div>
              <label className="text-sm font-medium mb-2 block">Timeout (ms)</label>
              <input
                type="number"
                value={settings.browserTimeout}
                onChange={(e) => setSettings({ ...settings, browserTimeout: parseInt(e.target.value) })}
                className="w-full px-3 py-2 rounded-md border bg-background"
              />
            </div>
            <div>
              <label className="text-sm font-medium mb-2 block">Screenshot Interval (ms)</label>
              <input
                type="number"
                value={settings.screenshotInterval}
                onChange={(e) => setSettings({ ...settings, screenshotInterval: parseInt(e.target.value) })}
                className="w-full px-3 py-2 rounded-md border bg-background"
              />
            </div>
          </CardContent>
        </Card>

        {/* AI Settings */}
        <Card>
          <CardHeader>
            <CardTitle>AI Settings</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div>
              <label className="text-sm font-medium mb-2 block">Temperature</label>
              <input
                type="number"
                step="0.1"
                min="0"
                max="1"
                value={settings.aiTemperature}
                onChange={(e) => setSettings({ ...settings, aiTemperature: parseFloat(e.target.value) })}
                className="w-full px-3 py-2 rounded-md border bg-background"
              />
            </div>
            <div>
              <label className="text-sm font-medium mb-2 block">Max Tokens</label>
              <input
                type="number"
                value={settings.aiMaxTokens}
                onChange={(e) => setSettings({ ...settings, aiMaxTokens: parseInt(e.target.value) })}
                className="w-full px-3 py-2 rounded-md border bg-background"
              />
            </div>
          </CardContent>
        </Card>

        {/* System Settings */}
        <Card>
          <CardHeader>
            <CardTitle>System Settings</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div>
              <label className="text-sm font-medium mb-2 block">Max Workers</label>
              <input
                type="number"
                min="1"
                max="10"
                value={settings.maxWorkers}
                onChange={(e) => setSettings({ ...settings, maxWorkers: parseInt(e.target.value) })}
                className="w-full px-3 py-2 rounded-md border bg-background"
              />
            </div>
          </CardContent>
        </Card>

        {/* Platform Settings */}
        <Card>
          <CardHeader>
            <CardTitle>Platform Settings</CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-sm text-muted-foreground">Configure platform-specific settings</p>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}
