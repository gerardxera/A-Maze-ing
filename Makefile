VENV_DIR := .venv
VENV_BIN := $(VENV_DIR)/bin
PYTHON   := $(VENV_BIN)/python3
UV       := uv
CONFIG   := config.txt
SRC      := mazegen ui a_maze_ing.py

.PHONY: install run debug clean fclean lint lint-strict build

install:
	$(UV) venv $(VENV_DIR)
	$(UV) pip install --python $(PYTHON) -r requirements.txt

run:
	$(PYTHON) a_maze_ing.py $(CONFIG)

debug:
	$(PYTHON) -m pdb a_maze_ing.py $(CONFIG)

build:
	rm -rf build dist *.egg-info
	$(UV) build
	cp dist/mazegen-*.whl .

clean:
	find . -path "./$(VENV_DIR)" -prune -o -type d -name "__pycache__" -prune -exec rm -rf {} +
	rm -rf .mypy_cache .pytest_cache .ruff_cache build dist *.egg-info

fclean: clean
	rm -rf $(VENV_DIR)

lint:
	$(PYTHON) -m flake8 $(SRC)
	$(PYTHON) -m mypy $(SRC) --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

lint-strict:
	$(PYTHON) -m flake8 $(SRC)
	$(PYTHON) -m mypy $(SRC) --strict
