# Makefile backend services
# make help - show usage
# NOTE: currently you should run this file with the venv already activated (source .venv/bin/activate)

# Define project folders for linting, etc; NOTE: at command line you can "make projects=common" to only operate on common, for example
projects := common api

# Define the python interpreter to use
V := .venv/bin/

# **********  help  **********
.PHONY: help
help: ## Show this help.
	@echo "\nUsage: 'make <target> [projects=project_name]' (omit projects to operate on all) where <target> is one of\n"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-30s\033[0m %s\n", $$1, $$2}'
	@echo "\nCheck the Makefile to know exactly what each target is doing.\n"


# ************************************************************************************************
# **********  PYTHON  ****************************************************************************

# **********  install-local  **********
.PHONY: install
install: dev-setup ## Setup dev environment and Install all requirements.txt packages in .venv (for local development, not docker)
	@echo "\nInstalling requirements..."
	${V}pip install -r requirements.txt


# **********  dev-setup  **********
.PHONY: dev-setup
dev-setup: ## Setup virtual environment (if not already setup) and install dev requirements
	@echo "\nCreating virtual environment (if needed)..."
	test -d .venv || python3 -m venv .venv
	@echo "\nInstalling dev dependencies..."
	${V}pip install -r dev-requirements.txt


# **********  requirements  **********
.PHONY: requirements
requirements: requirements.in ## Build requirements.txt from requirements.in
	@echo "\Make sure requirements.txt exists..."
	@test -e requirements.txt || touch requirements.txt
	@echo "\Compile requirements into requirements.txt..."
	${V}pip-compile --output-file requirements.txt requirements.in --resolver=backtracking --verbose
	${V}pip-compile --output-file dev-requirements.txt dev-requirements.in --resolver=backtracking --verbose
	@echo "\n*** Requirements updated, check requirements.in and requirements.txt and commit to git ***\n"


# **********  requirements-upgrade  **********
.PHONY: requirements-upgrade
requirements-upgrade: requirements.txt ## Upgrade packages in requirements.txt files to latest versions
	${V}pip-compile --upgrade --output-file requirements.txt requirements.in
	@echo "\n*** Requirements updated based on requirements.in and current requirements.txt; check requirements.txt and commit to git ***\n"


# **********  lint  **********
# - before command to ignore errors, so we perform all lint commands even if one fails
.PHONY: lint
lint: ## Lint code with [not isort yet], black, flake8, pyright, bandit (projects=directory to only operate on one directory)
# @echo "\n*** isort ***\n"
# -isort --profile=black --lines-after-imports=2 --check-only ${projects}
	@echo "\n*** black ***\n"
	-black --line-length=119 --check --diff ${projects}
	@echo "\n*** flake8 ***\n"
	-flake8 ${projects}
	@echo "\n*** pyright type checking ***\n"
	-pyright ${projects}
	@echo "\n*** bandit security checking ***\n"
	test -d baseline || touch baseline
	-bandit -r ${projects} -b baseline


# **********  bandit-baseline  **********
.PHONY: bandit-baseline
bandit-baseline: ## Create bandit baseline file 
	@echo "\n*** creating bandit baseine file ***\n"
	bandit -f json -o ./baseline -r ${projects}


# **********  format  **********
.PHONY: format 
format: ## Format code with [not isort yet] and black
# -isort --profile=black --lines-after-imports=2 .
	-black --line-length=119 .


# **********  test  **********
.PHONY: test
test: ## Run tests (not implemented yet)
	@echo "Running tests..."
	@echo "pytest -v ${projects}"


# ************************************************************************************************
# **********  DOCKER  ****************************************************************************

# **********  run  **********
.PHONY: run
run: docker-build docker-down docker-run docker-logs ## Build and run docker containers, then tail logs


.PHONY: run_local
run_local:
	source .venv/bin/activate \
		&& set -a && source .env.local && set +a \
		&& api/start.sh

.PHONY: run_local_worker
run_local_worker:
	source .venv/bin/activate \
		&& set -a && source .env.local && set +a \
		&& worker/start.sh

# **********  docker-build  **********
.PHONY: docker-build
docker-build: ## Build docker images
	@echo "\nBuilding docker images..."
	docker-compose build --ssh default=${HOME}/.ssh/id_ed25519_timelypymodels_ro

# **********  docker-rebuild  **********
.PHONY: docker-rebuild
docker-rebuild:
	@echo "\nForce rebuild of docker images with --no-cache..."
	docker-compose build --ssh default=${HOME}/.ssh/id_ed25519_timelypymodels_ro --no-cache

# **********  docker-run  **********
.PHONY: docker-run
docker-run: ## Run docker containers
	@echo "\nRunning docker containers..."
	docker-compose up -d


# **********  docker-down  **********
.PHONY: docker-down
docker-down: ## Stop docker containers
	@echo "\nStopping docker containers..."
	docker-compose down 


# **********  docker-restart  **********
.PHONY: docker-restart
docker-restart: ## Restart docker containers
	@echo "\nRestarting docker containers..."
	docker-compose restart


# **********  docker-clean  **********
.PHONY: docker-clean
docker-clean: ## Clean docker containers
	@echo "Cleaning docker containers..."
	docker-compose rm -f 


# **********  docker-logs  **********
.PHONY: docker-logs
docker-logs: ## Show docker logs
	@echo "\nShowing docker logs except mongo..."
	docker-compose logs --tail=100 --follow ${shell docker-compose ps --services | grep -v mongo}


# **********  mongo-fix  **********
.PHONY: mongo-fix
mongo-fix: ## Appy mongo replicaset fix
	@echo "\nFixing mongo replica set..."
	docker-compose exec mongo /mongo_init/mongo_startup.sh

