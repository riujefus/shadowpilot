import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/Card"
import { Users, Heart, MessageCircle, TrendingUp } from "lucide-react"
import { useStore } from "@/store/useStore"

export function Social() {
  const { selectedWorker } = useStore()

  return (
    <div className="p-6 space-y-6">
      <h1 className="text-2xl font-bold">Social Intelligence</h1>

      {!selectedWorker ? (
        <Card>
          <CardContent className="p-6">
            <p className="text-sm text-muted-foreground">Select a worker to view social intelligence</p>
          </CardContent>
        </Card>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Heart className="w-5 h-5 text-red-500" />
                Engagement Analysis
              </CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-sm text-muted-foreground">Visible engagement patterns and interaction summaries</p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <MessageCircle className="w-5 h-5 text-blue-500" />
                Content Categories
              </CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-sm text-muted-foreground">Content type analysis (travel, fashion, gaming, etc.)</p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <TrendingUp className="w-5 h-5 text-green-500" />
                Mood Analysis
              </CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-sm text-muted-foreground">Mood classification (happy, casual, sarcastic, etc.)</p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Users className="w-5 h-5 text-purple-500" />
                Relationship Heatmap
              </CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-sm text-muted-foreground">Interaction frequency and patterns</p>
            </CardContent>
          </Card>
        </div>
      )}
    </div>
  )
}
