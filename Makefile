ROOT_DIR := $(dir $(lastword $(MAKEFILE_LIST)))

# Default target
.DEFAULT_GOAL := help
VENV_DIR = $(ROOT_DIR)/.venv

# Python and pip
PYTHON = $(VENV_DIR)/bin/python
PIP = $(VENV_DIR)/bin/pip

# APP_DIR and APP_NAME
APP_DIR := $(shell basename $(CURDIR))
APP_NAME := $(APP_DIR)

# Create/upgrade Python virtual environment
define create_venv
	@if [ ! -d "$(VENV_DIR)" ]; then \
		echo "Creating virtual environment at $(VENV_DIR)"; \
		python3 -m venv $(VENV_DIR); \
	fi
	@if [ ! -f "$(PIP)" ]; then \
		echo "Upgrading pip in virtual environment"; \
		$(VENV_DIR)/bin/python -m pip install --upgrade pip; \
	fi
	@echo "Upgrading pip to latest version..."
	@"$(PYTHON)" -m pip install --upgrade pip
endef

# Function to run tests for an optional app name
# If no app is provided, iterate all apps under ./apps/* and aggregate summary
# Also supports root-level tests if apps directory doesn't exist
define run_tests
	@echo "Running unit tests..."
	@total_pass=0; total_time=0; total_tests=0; \
	app_name="$(1)"; \
	if [ -n "$$app_name" ]; then \
		dirs="$(CURDIR)/apps/$$app_name"; \
		if [ ! -d "$$dirs" ]; then \
			echo "No app directory found: $$dirs"; \
			exit 1; \
		fi; \
	else \
		if [ -d "$(CURDIR)/apps" ] && [ -n "$$(ls -A $(CURDIR)/apps 2>/dev/null)" ]; then \
			dirs="$(shell find $(CURDIR)/apps -mindepth 1 -maxdepth 1 -type d)"; \
		else \
			dirs=""; \
		fi; \
	fi; \
	if [ -z "$$dirs" ] && [ -d "$(CURDIR)/tests" ]; then \
		echo ""; \
		echo "Running root-level tests"; \
		out=$$(mktemp); \
		( cd $(CURDIR) && $(PYTHON) -m pytest -s -x -ra --durations=10 -vv tests > "$$out" 2>&1 ); status=$$?; \
		cat "$$out"; \
		pass_count=$$(grep -Eo "[0-9]+ passed" $$out | tail -1 | awk '{print $$1+0}'); \
		pass_count=$${pass_count:-0}; \
		time_sum=$$(grep -Eo " in [0-9.]+s" $$out | tail -1 | awk '{print $$2}' | tr -d 's'); \
		collected_count=$$(grep -Eo "collected [0-9]+ item(s)?" $$out | tail -1 | awk '{print $$2+0}'); \
		collected_count=$${collected_count:-0}; \
		if [ $$status -ne 0 ]; then \
			printf "\n\033[31m======================================== %s/%s passed in %s s =========================================\033[0m\n" "$$pass_count" "$$collected_count" "$$time_sum"; \
			rm -f "$$out"; \
			exit 1; \
		fi; \
		total_pass=$$((total_pass+pass_count)); \
		total_tests=$$((total_tests+collected_count)); \
		total_time=$$(awk -v a="$$total_time" -v b="$$time_sum" 'BEGIN{printf "%.2f", a + b}'); \
		rm -f "$$out"; \
	fi; \
	for dir in $$dirs; do \
		if [ -d $$dir/tests ]; then \
			echo ""; \
			echo "Running tests in $$dir"; \
			out=$$(mktemp); \
			( cd $$dir && ../../$(PYTHON) -m pytest -s -x -ra --durations=10 -vv tests > "$$out" 2>&1 ); status=$$?; \
			cat "$$out"; \
			pass_count=$$(grep -Eo "[0-9]+ passed" $$out | tail -1 | awk '{print $$1+0}'); \
			pass_count=$${pass_count:-0}; \
			time_sum=$$(grep -Eo " in [0-9.]+s" $$out | tail -1 | awk '{print $$2}' | tr -d 's'); \
			collected_count=$$(grep -Eo "collected [0-9]+ item(s)?" $$out | tail -1 | awk '{print $$2+0}'); \
			collected_count=$${collected_count:-0}; \
			if [ $$status -ne 0 ]; then \
				printf "\n\033[31m======================================== %s/%s passed in %s s =========================================\033[0m\n" "$$pass_count" "$$collected_count" "$$time_sum"; \
				rm -f "$$out"; \
				exit 1; \
			fi; \
			total_pass=$$((total_pass+pass_count)); \
			total_tests=$$((total_tests+collected_count)); \
			total_time=$$(awk -v a="$$total_time" -v b="$$time_sum" 'BEGIN{printf "%.2f", a + b}'); \
			rm -f "$$out"; \
		else \
			echo "Skipping $$dir — no tests/ directory found."; \
		fi; \
	done; \
		printf "\n\033[32m======================================== %s/%s passed in %s s =========================================\033[0m\n" "$$total_pass" "$$total_tests" "$$total_time";
endef

# Install requirements for [app] or all apps
define install_requirements
	@if [ -z "$(1)" ]; then \
		echo "Installing requirements for all apps, Requirements File: $(2)"; \
	else \
		echo "Installing requirements for App Name: $(1), Requirements File: $(2)"; \
	fi
	@find $(ROOT_DIR) -type f -name $(2) | while read req_file; do \
		req_dir=$$(basename $$(dirname $$req_file)); \
		if [ "$$req_dir" = "$(1)" ] || [ -z "$(1)" ]; then \
			echo "📦 Installing from $$req_file"; \
			$(PIP) install -r "$$req_file"; \
		fi; \
	done
endef

# Run app with uvicorn (root or apps/[app], optional port)
define run_debug
	@if [ -z "$(1)" ]; then \
		echo "Running from root directory..."; \
		app_dir=$(ROOT_DIR); \
		python_path=$(PYTHON); \
	else \
		app_dir=$(ROOT_DIR)/apps/$(1); \
		if [ ! -d $$app_dir ]; then \
			echo "No app directory found for app '$(1)'."; \
			exit 1; \
		fi; \
		python_path=../../$(PYTHON); \
	fi; \
	if [ -z "$(2)" ]; then \
		echo "Using free port: $(FREE_PORT)"; \
		cd $$app_dir && $(python_path) uvicorn app:x --reload --port $(FREE_PORT) --workers 4 --log-level debug; \
	else \
		echo "Using specified port: $(2)"; \
		cd $$app_dir && $(python_path) uvicorn app:x --reload --port $(2) --workers 4 --log-level debug; \
	fi
endef


# Help
help:
	@echo ""
	@echo "  Makefile for Python Service"
	@echo "------------------------------------------------------------------------------------------------"
	@echo "  Usage:"
	@echo "  make install [app]                      - Install prod deps (all or specific app)"
	@echo "  make install-dev [app]                  - Install prod+dev deps (all or specific)"
	@echo "  make test [app]                         - Run tests (all apps or specific)"
	@echo "  make run [app] [port]                   - Run service (default free port)"
	@echo "  make help                               - Show this help message"
	@echo "  make clean                              - Clean .venv and Python caches"
	@echo "------------------------------------------------------------------------------------------------"

# Create virtual environment if it doesn't exist
ensure-venv:
	$(call create_venv)

# Install runtime dependencies
install: ensure-venv
	$(eval APP_NAME_TO_INSTALL=$(word 1,$(filter-out $@,$(MAKECMDGOALS))))
	$(call install_requirements,$(APP_NAME_TO_INSTALL),requirements.txt)

# Install development dependencies
install-dev: install
	$(eval APP_NAME_TO_INSTALL=$(word 1,$(filter-out $@,$(MAKECMDGOALS))))
	$(call install_requirements,$(APP_NAME_TO_INSTALL),requirements-dev.txt)

# Test target: optional app name
test:
	$(eval APP_NAME_TO_TEST=$(word 1,$(filter-out $@,$(MAKECMDGOALS))))
	$(call create_venv)
	$(call install_requirements,$(APP_NAME_TO_TEST),requirements.txt)
	$(call install_requirements,$(APP_NAME_TO_TEST),requirements-dev.txt)
	$(call run_tests,$(APP_NAME_TO_TEST))

# Run the service locally
run:
	$(eval ARGS=$(filter-out $@,$(MAKECMDGOALS)))
	$(eval APP_NAME_TO_RUN=$(word 1,$(ARGS)))
	$(eval PORT_TO_USE=$(word 2,$(ARGS)))
	$(call create_venv)
	$(call install_requirements,$(APP_NAME_TO_RUN),requirements.txt)
	$(call run_debug,$(APP_NAME_TO_RUN),$(PORT_TO_USE))

# Clean up
clean:
	rm -rf $(VENV_DIR)
	find . -type f -name '*.pyc' -delete
	find . -type d -name '__pycache__' -delete

# Remove the app name from the list of goals so it doesn't interfere with make
%:
	@:
