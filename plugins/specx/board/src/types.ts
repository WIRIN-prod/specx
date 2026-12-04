namespace SpecxBoard {
  export const STATUSES = ["draft", "todo", "in-progress", "blocked", "in-review", "done", "cancelled"] as const;
  export type Status = (typeof STATUSES)[number];
  export const LANES: readonly Status[] = ["draft", "todo", "in-progress", "blocked", "in-review", "done"];
  export const PRIORITIES = ["urgent", "high", "medium", "low"] as const;
  export type Priority = (typeof PRIORITIES)[number];

  export interface LogEntry {
    time: string;
    text: string;
  }

  export interface Task {
    id: string;
    title?: string | null;
    status: Status;
    priority?: Priority;
    rank?: number | null;
    milestone?: string | null;
    agent?: string | null;
    branch?: string | null;
    pr?: string | null;
    depends_on?: string[];
    updated?: string | null;
    log?: LogEntry[];
  }

  export interface BoardData {
    generatedAt?: string;
    tasks: Task[];
  }
}

interface Window {
  SPECX_BOARD?: SpecxBoard.BoardData;
}
