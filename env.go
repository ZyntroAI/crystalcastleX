package main

import (
	"fmt"
	"os"
	"strings"
)

type Config struct {
	StorageBackend string
	SupabaseURL    string
	SupabaseKey    string
	Port           string
	LogLevel       string
}

func LoadConfig() (*Config, error) {
	cfg := &Config{
		StorageBackend: getEnv("STORAGE_BACKEND", "json"),
		SupabaseURL:    os.Getenv("SUPABASE_URL"),
		SupabaseKey:    os.Getenv("SUPABASE_ANON_KEY"),
		Port:           getEnv("PORT", "8080"),
		LogLevel:       getEnv("LOG_LEVEL", "info"),
	}

	// Validate
	if cfg.StorageBackend == "supabase" {
		var missing []string
		if cfg.SupabaseURL == "" {
			missing = append(missing, "SUPABASE_URL")
		}
		if cfg.SupabaseKey == "" {
			missing = append(missing, "SUPABASE_ANON_KEY")
		}
		if len(missing) > 0 {
			return nil, fmt.Errorf("supabase backend requires: %s", strings.Join(missing, ", "))
		}
	}

	return cfg, nil
}

func getEnv(key, fallback string) string {
	if v := os.Getenv(key); v != "" {
		return v
	}
	return fallback
}
