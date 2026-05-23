import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/Card"
import { Button } from "@/components/ui/Button"
import { Workflow, Plus, Play, Save, Download } from "lucide-react"

export function Workflows() {
  return (
    <div className="p-6 space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">Workflow Builder</h1>
        <Button>
          <Plus className="w-4 h-4 mr-2" />
          New Workflow
        </Button>
      </div>

      <Card className="h-[600px]">
        <CardHeader>
          <div className="flex items-center justify-between">
            <CardTitle className="flex items-center gap-2">
              <Workflow className="w-5 h-5" />
              Workflow Canvas
            </CardTitle>
            <div className="flex gap-2">
              <Button size="sm" variant="outline">
                <Save className="w-4 h-4 mr-2" />
                Save
              </Button>
              <Button size="sm" variant="outline">
                <Download className="w-4 h-4 mr-2" />
                Export
              </Button>
              <Button size="sm">
                <Play className="w-4 h-4 mr-2" />
                Run
              </Button>
            </div>
          </div>
        </CardHeader>
        <CardContent>
          <div className="h-[500px] border-2 border-dashed rounded-md flex items-center justify-center bg-muted/20">
            <div className="text-center text-muted-foreground">
              <Workflow className="w-12 h-12 mx-auto mb-4" />
              <p className="text-lg font-medium mb-2">Workflow Canvas</p>
              <p className="text-sm">Drag and drop nodes to build automation workflows</p>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}
