.PHONY: help install install-all test test-all lint fmt check skills-check mcp-db mcp-lit mcp-gpu gpu-http

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-18s\033[0m %s\n", $$1, $$2}'

# --- Installation ---

install: ## Install base dependencies (numpy, scipy, pandas, etc.)
	uv pip install -e ".[agent]"

install-all: ## Install everything including bio packages and test deps
	uv pip install -e ".[all]"

# --- Testing ---

test: ## Run smoke tests (base packages only)
	python -m pytest tests/test_skills_smoke.py -v --timeout=30

test-all: ## Run all tests including bio-dependent ones
	python -m pytest tests/ -v --timeout=60

# --- Code quality ---

lint: ## Lint with ruff
	ruff check bioagent/ tests/

fmt: ## Format with ruff
	ruff format bioagent/ tests/

check: lint test ## Lint + test

# --- Skill scripts ---

skills-check: ## Verify all 74 skill scripts pass --help
	@passed=0; failed=0; \
	for f in .claude/skills/*/scripts/*.py; do \
		if python3 "$$f" --help >/dev/null 2>&1; then \
			passed=$$((passed + 1)); \
		else \
			echo "FAIL: $$f"; \
			failed=$$((failed + 1)); \
		fi; \
	done; \
	echo "$$passed passed, $$failed failed"

# --- MCP Servers ---

mcp-db: ## Start database MCP server
	python -m bioagent.mcp_servers.database

mcp-lit: ## Start literature MCP server
	python -m bioagent.mcp_servers.literature

mcp-gpu: ## Start GPU services MCP server
	python -m bioagent.mcp_servers.gpu_services

gpu-http: ## Start GPU services HTTP server on port 8080
	python -m bioagent.mcp_servers.gpu_services --http 8080

# --- Agent ---

run: ## Run the biomedical agent (usage: make run Q="your question")
	python -m bioagent.orchestrator "$(Q)"
