# ─────────────────────────────────────────────
# ZyntroAI crystalcastleX — Dev, Redis & Quality Workflow
# ─────────────────────────────────────────────

SHELL        := /bin/bash
.SHELLFLAGS  := -eu -o pipefail -c

REDIS_NAME   := zyntro-redis
REDIS_PORT   := 6379
REDIS_IMAGE  := redis:7-alpine

HOST         ?= 0.0.0.0
PORT         ?= 8000
PYTHON       ?= python3
UVICORN      ?= uvicorn

.DEFAULT_GOAL := help

.PHONY: help
help: ## แสดงรายการคำสั่งทั้งหมด
	@awk 'BEGIN {FS = ":.*##"; printf "\nUsage:\n  make \033[36m<target>\033[0m\n\nTargets:\n"} /^[a-zA-Z0-9_-]+:.*?##/ { printf "  \033[36m%-18s\033[0m %s\n", $$1, $$2 }' $(MAKEFILE_LIST)

# ─── Redis Container ──────────────────────────
.PHONY: redis-up
redis-up: ## เริ่มหรือเปิด Redis Container แบบ idempotent
	@if docker ps -a --format '{{.Names}}' | grep -qx "$(REDIS_NAME)"; then \
		docker start "$(REDIS_NAME)" >/dev/null; \
		echo "Redis started: $(REDIS_NAME) ($(REDIS_PORT))"; \
	else \
		docker run -d \
			--name "$(REDIS_NAME)" \
			-p "$(REDIS_PORT):6379" \
			--restart unless-stopped \
			"$(REDIS_IMAGE)" >/dev/null; \
		echo "Redis created & started: $(REDIS_NAME) ($(REDIS_PORT))"; \
	fi

.PHONY: redis-down
redis-down: ## หยุดและลบ Redis Container
	@docker rm -f "$(REDIS_NAME)" >/dev/null 2>&1 || true
	@echo "Redis stopped & removed: $(REDIS_NAME)"

.PHONY: redis-restart
redis-restart: redis-down redis-up ## รีสตาร์ท Redis Container

.PHONY: redis-logs
redis-logs: ## ดู Log ของ Redis
	@docker logs -f "$(REDIS_NAME)"

.PHONY: redis-shell
redis-shell: ## เปิด Redis CLI
	@docker exec -it "$(REDIS_NAME)" redis-cli

.PHONY: redis-status
redis-status: ## ตรวจสอบสถานะ Redis
	@docker ps --filter "name=^/$(REDIS_NAME)$$" --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"

# ─── Development Server ───────────────────────
.PHONY: dev
dev: ## เริ่ม FastAPI dev server (ตั้ง HOST=/PORT= ได้)
	@$(UVICORN) main:app --reload --host "$(HOST)" --port "$(PORT)"

# ─── Testing ──────────────────────────────────
.PHONY: test
test: ## รัน pytest ทั้งหมด
	@$(PYTHON) -m pytest tests/ -v

.PHONY: test-cov
test-cov: ## รัน pytest พร้อมรายงาน coverage
	@$(PYTHON) -m pytest tests/ --cov=src --cov-report=term-missing --cov-report=html
	@echo "Coverage report: htmlcov/index.html"

.PHONY: k6-test
k6-test: ## รันโหลดเทสต์ด้วย k6
	@k6 run tests/performance/script.js

# ─── Quality & Security ───────────────────────
.PHONY: lint
lint: ## ตรวจ lint ด้วย ruff
	@ruff check .

.PHONY: format
format: ## จัดรูปแบบโค้ดด้วย ruff format
	@ruff format .

.PHONY: lint-fix
lint-fix: ## แก้ lint อัตโนมัติและจัดรูปแบบ
	@ruff check --fix .
	@ruff format .

.PHONY: typecheck
typecheck: ## ตรวจ type ด้วย pyright (ถ้าติดตั้งแล้ว)
	@pyright

# ─── Cleanup & Setup ──────────────────────────
.PHONY: clean
clean: ## ลบ cache และ artifact ชั่วคราว
	@find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	@find . -type f -name "*.pyc" -delete 2>/dev/null || true
	@rm -rf .pytest_cache .ruff_cache .coverage htmlcov dist build *.egg-info 2>/dev/null || true

.PHONY: setup
setup: redis-up help ## เตรียม Redis และแสดงรายการคำสั่ง
