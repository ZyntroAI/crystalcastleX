package main

import (
	"net/http"
	"net/http/httptest"
	"testing"
)

// ---------------------------------------------------------------------------
// UI & Navigation
// ---------------------------------------------------------------------------
func TestUIAndNav(t *testing.T) {
	t.Parallel()
	req := httptest.NewRequest("GET", "/", nil)
	w := httptest.NewRecorder()

	serveUI(w, req)

	if w.Code != http.StatusOK {
		t.Fatalf("expected status 200, got %d", w.Code) // Fatal = stop immediately
	}
	if w.Body.Len() < 1000 {
		t.Errorf("body too short: got %d bytes, expected at least 1000 (should contain table + navbar)", w.Body.Len())
	}
}

// ---------------------------------------------------------------------------
// Redirect Handler — Table-Driven Tests
// ---------------------------------------------------------------------------
func TestRedirect(t *testing.T) {
	t.Parallel()

	tests := []struct {
		name         string
		query        string
		wantStatus   int
		wantLocation string
	}{
		{
			name:         "valid redirect to /logs",
			query:        "?to=/logs",
			wantStatus:   http.StatusSeeOther,
			wantLocation: "/logs",
		},
		{
			name:         "valid redirect to /dashboard",
			query:        "?to=/dashboard",
			wantStatus:   http.StatusSeeOther,
			wantLocation: "/dashboard",
		},
		{
			name:         "missing 'to' parameter",
			query:        "",
			wantStatus:   http.StatusBadRequest,
			wantLocation: "",
		},
		{
			name:         "empty 'to' value",
			query:        "?to=",
			wantStatus:   http.StatusBadRequest,
			wantLocation: "",
		},
	}

	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			t.Parallel()
			req := httptest.NewRequest("GET", "/redirect"+tt.query, nil)
			w := httptest.NewRecorder()

			redirectHandler(w, req)

			if w.Code != tt.wantStatus {
				t.Errorf("status = %d, want %d", w.Code, tt.wantStatus)
			}
			if tt.wantLocation != "" && w.Header().Get("Location") != tt.wantLocation {
				t.Errorf("Location = %q, want %q", w.Header().Get("Location"), tt.wantLocation)
			}
		})
	}
}

// ---------------------------------------------------------------------------
// Job Toggle — with Isolation & Proper Locking
// ---------------------------------------------------------------------------
func TestJobToggle(t *testing.T) {
	// Save original state & restore after test → ISOLATION
	mu.Lock()
	originalState := make([]Job, len(jobs))
	copy(originalState, jobs)
	t.Cleanup(func() {
		jobs = originalState
		mu.Unlock()
	})
	mu.Unlock()

	// ✅ Find job by name instead of hardcoded index
	jobName := "zyntro-start"

	req := httptest.NewRequest("POST", "/api/toggle/"+jobName, nil)
	w := httptest.NewRecorder()
	apiToggle(w, req)

	// Verify HTTP status
	if w.Code != http.StatusOK {
		t.Errorf("status = %d, want 200", w.Code)
	}

	// Read state WITH lock held
	mu.Lock()
	defer mu.Unlock()

	// Find the toggled job
	found := false
	for i := range jobs {
		if jobs[i].Name == jobName {
			found = true
			// Expect toggled from original
			original := originalState[i].Enabled
			want := !original
			if jobs[i].Enabled != want {
				t.Errorf("%s.Enabled = %v, want %v (toggled from %v)",
					jobName, jobs[i].Enabled, want, original)
			}
			break
		}
	}
	if !found {
		t.Errorf("job %q not found in jobs list", jobName)
	}
}

// ---------------------------------------------------------------------------
// Log Append — with Isolation
// ---------------------------------------------------------------------------
func TestLogAppend(t *testing.T) {
	// Save/restore logs to prevent test pollution
	mu.Lock()
	originalLogs := make([]LogEntry, len(logs))
	copy(originalLogs, logs)
	t.Cleanup(func() {
		logs = originalLogs
		mu.Unlock()
	})
	mu.Unlock()

	before := len(logs)
	addLog("test", "ทดสอบ", nil)

	mu.Lock()
	after := len(logs)
	mu.Unlock()

	if after != before+1 {
		t.Errorf("log count = %d, want %d (before: %d)", after, before+1, before)
	}

	// Verify the content too
	mu.Lock()
	lastLog := logs[len(logs)-1]
	mu.Unlock()

	if lastLog.Level != "test" {
		t.Errorf("last log Level = %q, want %q", lastLog.Level, "test")
	}
	if lastLog.Message != "ทดสอบ" {
		t.Errorf("last log Message = %q, want %q", lastLog.Message, "ทดสอบ")
	}
}
