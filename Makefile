PACKAGES_PATH = $(shell go list -f '{{ .Dir }}' ./...)

.PHONY: all
all: format code-quality check-dependencies test

.PHONY: code-quality
code-quality:
	@echo "=> Executing code quality"
	@python -m pylint --recursive=y  --rcfile=.code_quality/.pylintrc .

.PHONY: format
format:
	@echo "=> Executing code quality"
	@python -m black --config .code_quality/pyproject_black.toml .

.PHONY: check-dependencies
check-dependencies:
	@echo "=> Executing check dependencies"
	@fury dependencies validate -t python

.PHONY: test
test:
	@echo "=> Executing tests"
	@python -m coverage run --source=. -m pytest && coverage html && open ./htmlcov/index.html

.PHONY: update-dependencies
update-dependencies:
	@echo "=> Updating dependencies"
	@poetry update
