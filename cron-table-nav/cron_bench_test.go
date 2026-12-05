package main

import (
	"testing"
)

func BenchmarkAddLog(b *testing.B) {
	// Reset state
	mu.Lock()
	logs = []LogEntry{}
	mu.Unlock()

	b.ResetTimer()
	b.RunParallel(func(pb *testing.PB) {
		i := 0
		for pb.Next() {
			addLog("bench", "test message", map[string]int{"i": i})
			i++
		}
	})
}

func BenchmarkSaveLogsJSON(b *testing.B) {
	store := NewJSONStorage("./data")
	// Seed with 1000 entries
	mu.Lock()
	logs = make([]LogEntry, 1000)
	for i := range logs {
		logs[i] = LogEntry{ID: "x", Level: "info", Message: "test", CreatedAt: time.Now()}
	}
	mu.Unlock()

	b.ResetTimer()
	for i := 0; i < b.N; i++ {
		_ = store.SaveLogs(logs)
	}
}
