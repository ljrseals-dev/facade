.PHONY: install test demo clean
install:
	pip install -e ".[dev]"
test:
	pytest
demo:
	PYTHONPATH=. python scripts/demo.py
clean:
	rm -rf .gb_workspaces build dist *.egg-info .pytest_cache
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
