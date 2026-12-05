package main

import (
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"os"
	"path/filepath"
	"time"

	"github.com/supabase-community/supabase-go"
)

// ============================================================================
// Storage Interface — Common API for JSON and Supabase
// ============================================================================

type StorageBackend interface {
	SaveJobs(jobs []Job) error
	LoadJobs() ([]Job, error)
	SaveLogs(logs []LogEntry) error
	LoadLogs() ([]LogEntry, error)
	Close() error
}

// ============================================================================
// JSON File Backend (existing implementation — unchanged)
// ============================================================================

type JSONStorage struct {
	dataDir  string
	jobsFile string
	logsFile string
}

func NewJSONStorage(dataDir string) *JSONStorage {
	_ = os.MkdirAll(dataDir, 0755)
	return &JSONStorage{
		dataDir:  dataDir,
		jobsFile: filepath.Join(dataDir, "jobs.json"),
		logsFile: filepath.Join(dataDir, "logs.json"),
	}
}

func (s *JSONStorage) SaveJobs(jobs []Job) error {
	data, err := json.MarshalIndent(jobs, "", "  ")
	if err != nil {
		return err
	}
	return os.WriteFile(s.jobsFile, data, 0644)
}

func (s *JSONStorage) LoadJobs() ([]Job, error) {
	data, err := os.ReadFile(s.jobsFile)
	if errors.Is(err, os.ErrNotExist) {
		return nil, err
	}
	var jobs []Job
	err = json.Unmarshal(data, &jobs)
	return jobs, err
}

func (s *JSONStorage) SaveLogs(logs []LogEntry) error {
	data, err := json.MarshalIndent(logs, "", "  ")
	if err != nil {
		return err
	}
	return os.WriteFile(s.logsFile, data, 0644)
}

func (s *JSONStorage) LoadLogs() ([]LogEntry, error) {
	data, err := os.ReadFile(s.logsFile)
	if errors.Is(err, os.ErrNotExist) {
		return []LogEntry{}, nil
	}
	var logs []LogEntry
	err = json.Unmarshal(data, &logs)
	return logs, err
}

func (s *JSONStorage) Close() error { return nil }

// ============================================================================
// Supabase Backend
// ============================================================================

type SupabaseStorage struct {
	client       *supabase.Client
	ctx          context.Context
	jobsTable    string
	logsTable    string
	maxLogEntries int
}

type SupabaseJobRow struct {
	ID          string    `json:"id"`
	Name        string    `json:"name"`
	Label       string    `json:"label"`
	Enabled     bool      `json:"enabled"`
	CronExpr    string    `json:"cron_expr"`
	Description string    `json:"description"`
	LastRun     time.Time `json:"last_run,omitempty"`
	NextRun     time.Time `json:"next_run,omitempty"`
	UpdatedAt   time.Time `json:"updated_at,omitempty"`
}

type SupabaseLogRow struct {
	ID        string    `json:"id"`
	Level     string    `json:"level"`
	Message   string    `json:"message"`
	Details   any       `json:"details,omitempty"`
	CreatedAt time.Time `json:"created_at"`
}

func NewSupabaseStorage(url, anonKey, jobsTable, logsTable string, maxLogs int) (*SupabaseStorage, error) {
	client, err := supabase.NewClient(url, anonKey, nil)
	if err != nil {
		return nil, fmt.Errorf("supabase init: %w", err)
	}
	return &SupabaseStorage{
		client:        client,
		ctx:           context.Background(),
		jobsTable:     jobsTable,
		logsTable:     logsTable,
		maxLogEntries: maxLogs,
	}, nil
}

// --- Jobs ---

func (s *SupabaseStorage) SaveJobs(jobs []Job) error {
	rows := make([]SupabaseJobRow, len(jobs))
	now := time.Now()
	for i, j := range jobs {
		rows[i] = SupabaseJobRow{
			ID:          j.ID,
			Name:        j.Name,
			Label:       j.Label,
			Enabled:     j.Enabled,
			CronExpr:    j.CronExpr,
			Description: j.Description,
			LastRun:     j.LastRun,
			NextRun:     j.NextRun,
			UpdatedAt:   now,
		}
	}

	// Upsert: insert or update based on ID
	_, _, err := s.client.From(s.jobsTable).Upsert(rows, "id").Execute(s.ctx)
	if err != nil {
		return fmt.Errorf("supabase save jobs: %w", err)
	}
	return nil
}

func (s *SupabaseStorage) LoadJobs() ([]Job, error) {
	var rows []SupabaseJobRow
	_, err := s.client.From(s.jobsTable).
		Select("*", "", false).
		Order("name", &supabase.OrderOptions{Ascending: true}).
		Execute(s.ctx, &rows)
	if err != nil {
		return nil, fmt.Errorf("supabase load jobs: %w", err)
	}

	jobs := make([]Job, len(rows))
	for i, r := range rows {
		jobs[i] = Job{
			ID:          r.ID,
			Name:        r.Name,
			Label:       r.Label,
			Enabled:     r.Enabled,
			CronExpr:    r.CronExpr,
			Description: r.Description,
			LastRun:     r.LastRun,
			NextRun:     r.NextRun,
			// CronID is runtime-only, not persisted
		}
	}
	return jobs, nil
}

// --- Logs ---

func (s *SupabaseStorage) SaveLogs(logs []LogEntry) error {
	// Only append — find what's new and insert only those
	existing, err := s.LoadLogs()
	if err != nil {
		return err
	}

	existingIDs := make(map[string]bool, len(existing))
	for _, e := range existing {
		existingIDs[e.ID] = true
	}

	var newRows []SupabaseLogRow
	for _, l := range logs {
		if !existingIDs[l.ID] {
			newRows = append(newRows, SupabaseLogRow{
				ID:        l.ID,
				Level:     l.Level,
				Message:   l.Message,
				Details:   l.Details,
				CreatedAt: l.CreatedAt,
			})
		}
	}

	if len(newRows) == 0 {
		return nil // nothing new to save
	}

	_, _, err = s.client.From(s.logsTable).Insert(newRows, "", false).Execute(s.ctx)
	if err != nil {
		return fmt.Errorf("supabase save logs: %w", err)
	}

	// Prune old entries if needed
	if len(logs) > s.maxLogEntries {
		// Keep only the newest N — delete older ones via timestamp
		cutoff := logs[len(logs)-s.maxLogEntries].CreatedAt
		_, err = s.client.From(s.logsTable).
			Lt("created_at", cutoff).
			Execute(s.ctx, nil)
		if err != nil {
			fmt.Printf("⚠️ Could not prune old logs: %v\n", err)
		}
	}

	return nil
}

func (s *SupabaseStorage) LoadLogs() ([]LogEntry, error) {
	var rows []SupabaseLogRow
	_, err := s.client.From(s.logsTable).
		Select("*", "", false).
		Order("created_at", &supabase.OrderOptions{Ascending: false}).
		Limit(s.maxLogEntries, "").
		Execute(s.ctx, &rows)
	if err != nil {
		return nil, fmt.Errorf("supabase load logs: %w", err)
	}

	logs := make([]LogEntry, len(rows))
	for i, r := range rows {
		logs[i] = LogEntry{
			ID:        r.ID,
			Level:     r.Level,
			Message:   r.Message,
			Details:   r.Details,
			CreatedAt: r.CreatedAt,
		}
	}
	// Reverse back to chronological order (newest at end)
	for i, j := 0, len(logs)-1; i < j; i, j = i+1, j-1 {
		logs[i], logs[j] = logs[j], logs[i]
	}
	return logs, nil
}

func (s *SupabaseStorage) Close() error { return nil }

// ============================================================================
// Storage Factory
// ============================================================================

func NewStorageFromEnv() (StorageBackend, error) {
	useSupabase := os.Getenv("STORAGE_BACKEND") == "supabase"

	if useSupabase {
		url := os.Getenv("SUPABASE_URL")
		key := os.Getenv("SUPABASE_ANON_KEY")
		if url == "" || key == "" {
			return nil, errors.New("SUPABASE_URL or SUPABASE_ANON_KEY not set")
		}
		return NewSupabaseStorage(
			url,
			key,
			getEnvDefault("SUPABASE_JOBS_TABLE", "cron_jobs"),
			getEnvDefault("SUPABASE_LOGS_TABLE", "cron_logs"),
			maxLogEntries,
		)
	}
	// Default: JSON storage
	return NewJSONStorage(dataDir), nil
}

func getEnvDefault(key, fallback string) string {
	if v := os.Getenv(key); v != "" {
		return v
	}
	return fallback
}
