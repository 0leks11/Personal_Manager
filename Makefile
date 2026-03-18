PYTHON ?= python3

.PHONY: install run test compile

install:
	$(PYTHON) -m pip install -e .[dev]

run:
	uvicorn life_os.main:app --reload

test:
	$(PYTHON) -m pytest

compile:
	$(PYTHON) -m compileall src tests
