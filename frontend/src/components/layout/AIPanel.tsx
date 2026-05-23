import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/Card"
import { Button } from "@/components/ui/Button"
import { Eye, Brain, MessageSquare, X } from "lucide-react"
import { useStore } from "@/store/useStore"
import { useState } from "react"

export function AIPanel() {
  const { aiPanelOpen, setAiPanelOpen, selectedWorker } = useStore()
  const [activeTab, setActiveTab] = useState<"vision" | "reasoning" | "conversation">("vision")

  if (!aiPanelOpen) {
    return (
      <button
        onClick={() => setAiPanelOpen(true)}
        className="fixed right-0 top-1/2 -translate-y-1/2 bg-primary text-primary-foreground p-2 rounded-l-md"
      >
        <MessageSquare className="w-5 h-5" />
      </button>
    )
  }

  return (
    <div className="w-80 border-l bg-background h-full flex flex-col">
      <div className="p-4 border-b flex items-center justify-between">
        <h2 className="text-lg font-semibold">AI Panel</h2>
        <Button variant="ghost" size="icon" onClick={() => setAiPanelOpen(false)}>
          <X className="w-4 h-4" />
        </Button>
      </div>

      <div className="p-2 border-b flex gap-1">
        <Button
          variant={activeTab === "vision" ? "default" : "ghost"}
          size="sm"
          onClick={() => setActiveTab("vision")}
          className="flex-1"
        >
          <Eye className="w-4 h-4 mr-2" />
          Vision
        </Button>
        <Button
          variant={activeTab === "reasoning" ? "default" : "ghost"}
          size="sm"
          onClick={() => setActiveTab("reasoning")}
          className="flex-1"
        >
          <Brain className="w-4 h-4 mr-2" />
          Reasoning
        </Button>
        <Button
          variant={activeTab === "conversation" ? "default" : "ghost"}
          size="sm"
          onClick={() => setActiveTab("conversation")}
          className="flex-1"
        >
          <MessageSquare className="w-4 h-4 mr-2" />
          Chat
        </Button>
      </div>

      <div className="flex-1 overflow-auto p-4">
        {activeTab === "vision" && (
          <Card>
            <CardHeader>
              <CardTitle className="text-sm">Vision Analysis</CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-sm text-muted-foreground">
                {selectedWorker 
                  ? `Vision analysis for worker: ${selectedWorker}`
                  : "Select a worker to see vision analysis"}
              </p>
            </CardContent>
          </Card>
        )}

        {activeTab === "reasoning" && (
          <Card>
            <CardHeader>
              <CardTitle className="text-sm">Reasoning</CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-sm text-muted-foreground">
                AI reasoning and decision-making output will appear here.
              </p>
            </CardContent>
          </Card>
        )}

        {activeTab === "conversation" && (
          <Card>
            <CardHeader>
              <CardTitle className="text-sm">Conversation</CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-sm text-muted-foreground">
                Conversation suggestions and AI chat will appear here.
              </p>
            </CardContent>
          </Card>
        )}
      </div>
    </div>
  )
}
