import { create } from 'zustand';

interface Worker {
  worker_id: string;
  name: string;
  platform: string;
  status: string;
}

interface Activity {
  id: number;
  worker_id: string;
  platform: string;
  action: string;
  result: string;
  details?: string;
  timestamp: string;
}

interface Screenshot {
  id: number;
  worker_id: string;
  platform: string;
  file_path: string;
  ai_summary: string;
  timestamp: string;
}

interface AppState {
  // Workers
  workers: Worker[];
  selectedWorker: string | null;
  setWorkers: (workers: Worker[]) => void;
  setSelectedWorker: (workerId: string | null) => void;

  // Activities
  activities: Activity[];
  setActivities: (activities: Activity[]) => void;
  addActivity: (activity: Activity) => void;

  // Screenshots
  screenshots: Screenshot[];
  setScreenshots: (screenshots: Screenshot[]) => void;
  addScreenshot: (screenshot: Screenshot) => void;

  // Bot Status
  botStatus: 'idle' | 'running' | 'paused' | 'stopped';
  setBotStatus: (status: 'idle' | 'running' | 'paused' | 'stopped') => void;

  // Models
  activeVisionModel: string;
  activeReasoningModel: string;
  setActiveVisionModel: (model: string) => void;
  setActiveReasoningModel: (model: string) => void;

  // UI State
  sidebarOpen: boolean;
  aiPanelOpen: boolean;
  setSidebarOpen: (open: boolean) => void;
  setAiPanelOpen: (open: boolean) => void;
}

export const useStore = create<AppState>((set) => ({
  // Workers
  workers: [],
  selectedWorker: null,
  setWorkers: (workers) => set({ workers }),
  setSelectedWorker: (workerId) => set({ selectedWorker: workerId }),

  // Activities
  activities: [],
  setActivities: (activities) => set({ activities }),
  addActivity: (activity) => set((state) => ({ activities: [activity, ...state.activities] })),

  // Screenshots
  screenshots: [],
  setScreenshots: (screenshots) => set({ screenshots }),
  addScreenshot: (screenshot) => set((state) => ({ screenshots: [screenshot, ...state.screenshots] })),

  // Bot Status
  botStatus: 'idle',
  setBotStatus: (status) => set({ botStatus: status }),

  // Models
  activeVisionModel: 'qwen2.5-vl',
  activeReasoningModel: 'qwen3',
  setActiveVisionModel: (model) => set({ activeVisionModel: model }),
  setActiveReasoningModel: (model) => set({ activeReasoningModel: model }),

  // UI State
  sidebarOpen: true,
  aiPanelOpen: true,
  setSidebarOpen: (open) => set({ sidebarOpen: open }),
  setAiPanelOpen: (open) => set({ aiPanelOpen: open }),
}));
