import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/Card"
import { Button } from "@/components/ui/Button"
import { MessageSquare, Send, Copy, Check } from "lucide-react"
import { useState } from "react"

export function Conversation() {
  const [context, setContext] = useState("")
  const [message, setMessage] = useState("")
  const [tone, setTone] = useState("friendly")
  const [suggestions, setSuggestions] = useState<string[]>([])
  const [copied, setCopied] = useState<number | null>(null)

  const tones = ["friendly", "funny", "casual", "respectful", "confident"]

  const handleGenerateSuggestions = async () => {
    try {
      const { apiService } = await import("@/services/api")
      const res = await apiService.getSuggestions(context, message, tone)
      if (res.data) setSuggestions(res.data.suggestions || [])
    } catch (error) {
      console.error("Failed to generate suggestions:", error)
    }
  }

  const handleCopy = (text: string, index: number) => {
    navigator.clipboard.writeText(text)
    setCopied(index)
    setTimeout(() => setCopied(null), 2000)
  }

  return (
    <div className="p-6 space-y-6">
      <h1 className="text-2xl font-bold">Conversation Copilot</h1>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Input */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <MessageSquare className="w-5 h-5" />
              Generate Suggestions
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div>
              <label className="text-sm font-medium mb-2 block">Context</label>
              <textarea
                value={context}
                onChange={(e) => setContext(e.target.value)}
                placeholder="Provide context about the conversation..."
                className="w-full px-3 py-2 rounded-md border bg-background min-h-[100px]"
              />
            </div>
            <div>
              <label className="text-sm font-medium mb-2 block">Message to Reply To</label>
              <textarea
                value={message}
                onChange={(e) => setMessage(e.target.value)}
                placeholder="Enter the message you want to reply to..."
                className="w-full px-3 py-2 rounded-md border bg-background min-h-[80px]"
              />
            </div>
            <div>
              <label className="text-sm font-medium mb-2 block">Tone</label>
              <div className="flex flex-wrap gap-2">
                {tones.map((t) => (
                  <button
                    key={t}
                    onClick={() => setTone(t)}
                    className={`px-3 py-1 rounded-md text-sm ${
                      tone === t
                        ? "bg-primary text-primary-foreground"
                        : "bg-secondary text-secondary-foreground hover:bg-secondary/80"
                    }`}
                  >
                    {t}
                  </button>
                ))}
              </div>
            </div>
            <Button onClick={handleGenerateSuggestions} className="w-full">
              <Send className="w-4 h-4 mr-2" />
              Generate Suggestions
            </Button>
          </CardContent>
        </Card>

        {/* Suggestions */}
        <Card>
          <CardHeader>
            <CardTitle>Suggested Replies</CardTitle>
          </CardHeader>
          <CardContent>
            {suggestions.length === 0 ? (
              <p className="text-sm text-muted-foreground">Generate suggestions to see them here</p>
            ) : (
              <div className="space-y-3">
                {suggestions.map((suggestion, index) => (
                  <div key={index} className="p-3 border rounded-md">
                    <p className="text-sm mb-2">{suggestion}</p>
                    <div className="flex gap-2">
                      <Button size="sm" variant="outline" onClick={() => handleCopy(suggestion, index)}>
                        {copied === index ? (
                          <Check className="w-4 h-4" />
                        ) : (
                          <Copy className="w-4 h-4" />
                        )}
                      </Button>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  )
}
