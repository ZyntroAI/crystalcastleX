type LogLevel = "debug" | "info" | "warn" | "error" | "system";

interface LogEntry {
  level: LogLevel;
  message: string;
  details?: Record<string, unknown>;
  timestamp: string;
}

const SUPABASE_LOG_ENDPOINT = "/api/logs";

class Logger {
  private async send(entry: LogEntry) {
    try {
      await fetch(SUPABASE_LOG_ENDPOINT, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(entry),
      });
    } catch {
      // Silently fail — never break the app for logging
    }
  }

  log(level: LogLevel, message: string, details?: Record<string, unknown>) {
    const entry: LogEntry = {
      level,
      message,
      details,
      timestamp: new Date().toISOString(),
    };
    console[level === "system" ? "info" : level](`[${level.toUpperCase()}] ${message}`, details ?? "");
    this.send(entry);
  }

  debug = (m: string, d?: Record<string, unknown>) => this.log("debug", m, d);
  info = (m: string, d?: Record<string, unknown>) => this.log("info", m, d);
  warn = (m: string, d?: Record<string, unknown>) => this.log("warn", m, d);
  error = (m: string, d?: Record<string, unknown>) => this.log("error", m, d);
  system = (m: string, d?: Record<string, unknown>) => this.log("system", m, d);
}

export const logger = new Logger();
