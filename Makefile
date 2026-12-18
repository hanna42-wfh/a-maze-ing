.PHONY: install run debug clean lint lint-strict test

install:
	python3 -m venv .venv
	.venv/bin/python -m pip install --upgrade pip
	.venv/bin/python -m pip install flake8 mypy pytest build

run:
	.venv/bin/python a_maze_ing.py config.txt

debug:
	.venv/bin/python -m pdb a_maze_ing.py config.txt

clean:
	rm -rf __pycache__ .mypy_cache

lint:
	.venv/bin/python -m flake8 . && .venv/bin/python -m mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

lint-strict:
	.venv/bin/python -m flake8 . && .venv/bin/python -m mypy . --strict

test:
	.venv/bin/python -m pytest -q
