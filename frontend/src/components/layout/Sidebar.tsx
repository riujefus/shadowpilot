import { Link, useLocation } from "react-router-dom"
import { cn } from "@/utils/cn"
import { useStore } from "@/store/useStore"
import { 
  LayoutDashboard, 
  Bot, 
  Cpu, 
  Image as ImageIcon, 
  Activity, 
  MessageSquare, 
  Workflow, 
  Settings,
  BarChart3,
  Users
} from "lucide-react"

const navigation = [
  { name: "Dashboard", href: "/", icon: LayoutDashboard },
  { name: "Control Center", href: "/control", icon: Bot },
  { name: "Models", href: "/models", icon: Cpu },
  { name: "Screenshots", href: "/screenshots", icon: ImageIcon },
  { name: "Activity", href: "/activity", icon: Activity },
  { name: "Analytics", href: "/analytics", icon: BarChart3 },
  { name: "Conversation", href: "/conversation", icon: MessageSquare },
  { name: "Social Intelligence", href: "/social", icon: Users },
  { name: "Workflows", href: "/workflows", icon: Workflow },
  { name: "Settings", href: "/settings", icon: Settings },
]

export function Sidebar() {
  const location = useLocation()
  const { sidebarOpen, setSidebarOpen } = useStore()

  return (
    <>
      {sidebarOpen && (
        <button
          className="fixed inset-0 z-30 bg-background/70 backdrop-blur-sm lg:hidden"
          onClick={() => setSidebarOpen(false)}
          aria-label="Close navigation"
        />
      )}
      <aside
        className={cn(
          "fixed inset-y-16 left-0 z-40 flex w-64 shrink-0 flex-col border-r bg-background transition-transform lg:static lg:inset-auto lg:z-auto lg:translate-x-0",
          sidebarOpen ? "translate-x-0" : "-translate-x-full"
        )}
      >
      <div className="border-b p-4">
        <h2 className="text-sm font-semibold uppercase text-muted-foreground">Navigation</h2>
      </div>
      
      <nav className="flex-1 space-y-1 overflow-auto p-3">
        {navigation.map((item) => {
          const isActive = location.pathname === item.href
          return (
            <Link
              key={item.name}
              to={item.href}
              onClick={() => setSidebarOpen(false)}
              className={cn(
                "flex items-center gap-3 rounded-md px-3 py-2.5 text-sm font-medium transition-colors",
                isActive
                  ? "bg-primary text-primary-foreground"
                  : "text-muted-foreground hover:bg-accent hover:text-accent-foreground"
              )}
            >
              <item.icon className="h-4 w-4 shrink-0" />
              <span className="truncate">{item.name}</span>
            </Link>
          )
        })}
      </nav>
      </aside>
    </>
  )
}
