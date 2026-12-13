PYTHON = python3

install:
	$(PYTHON) -m pip install pydantic python-dotenv flake8 mypy build

run:
	$(PYTHON) a_maze_ing.py config.txt

debug:
	$(PYTHON) -m pdb a_maze_ing.py config.txt

clean:
	rm -rf __pycache__ mazegen/__pycache__ .mypy_cache build dist *.egg-info

SRC = a_maze_ing.py parsing.py display.py maze_analyzer.py mazegen

lint:
	flake8 $(SRC)
	mypy $(SRC) --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

lint-strict:
	flake8 $(SRC)
	mypy $(SRC) --strict

package:
	$(PYTHON) -m build
	cp dist/mazegen-*.whl .

.PHONY: install run debug clean lint lint-strict package
