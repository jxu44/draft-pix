.PHONY: all install lint test data embeddings index evaluate demo clean

all: install data embeddings index evaluate

install:
	uv sync --extra dev

lint:
	ruff check src/ scripts/ tests/
	black --check src/ scripts/ tests/

format:
	ruff check --fix src/ scripts/ tests/
	black src/ scripts/ tests/

test:
	pytest tests/ -v

data:
	python scripts/01_download_raw.py
	python scripts/02_build_processed.py

embeddings:
	python scripts/03_train_embeddings.py

index:
	python scripts/04_build_index.py

evaluate:
	python scripts/05_evaluate.py

demo:
	streamlit run scripts/run_demo.py

clean:
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -name "*.pyc" -delete 2>/dev/null || true
	rm -rf .ruff_cache .pytest_cache htmlcov .coverage
