.PHONY: all lint test demo
all: lint test demo

lint:
	ruff check .
	ruff format --check .
	mypy
	scripts/check-hexagonal.sh

# La aceptación (4 pares y escala 300) corre también en make demo, con la tabla.
test:
	python -m pytest -q

demo:
	scripts/demo.sh
