VENV_DIR := .venv
VENV_BIN := $(VENV_DIR)/bin
PYTHON   := $(VENV_BIN)/python3
PIP      := $(VENV_BIN)/pip
CONFIG   := config.txt
SRC      := mazegen ui a_maze_ing.py

.PHONY: install run debug clean f lint lint-strict build

install:
	python3 -m venv $(VENV_DIR)
	$(PIP) install --upgrade pip
	$(PIP) install -r requirements.txt

run:
	$(PYTHON) a_maze_ing.py $(CONFIG)

debug:
	$(PYTHON) -m pdb a_maze_ing.py $(CONFIG)

build:
	rm -rf build dist *.egg-info
	$(PYTHON) -m build
	cp dist/mazegen-*.whl .

clean:
	find . -path "./$(VENV_DIR)" -prune -o -type d -name "__pycache__" -prune -exec rm -rf {} +
	rm -rf .mypy_cache .pytest_cache .ruff_cache build dist *.egg-info

fclean: clean
	rm -rf $(VENV_DIR)

lint:
	$(PYTHON) -m flake8 .
	$(PYTHON) -m mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

lint-strict:
	$(PYTHON) -m flake8 .
	$(PYTHON) -m mypy . --strict
