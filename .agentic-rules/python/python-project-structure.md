# Python Project Structure & Dependency Management

Guidelines for organizing Python projects and managing dependencies, virtual environments, and package distribution.

---

## 1. Project Layout & Organization

```
# Standard src layout (recommended) - prevents accidental imports, enforces proper installation
project-root/
├── src/mypackage/{__init__.py, core/models.py, services/user_service.py, utils/helpers.py}
├── tests/{conftest.py, test_*.py}  # unit/, integration/ subdirectories
├── docs/, scripts/                # Documentation, development scripts
├── pyproject.toml                 # Modern config (preferred over requirements.txt)
├── .env.example, .gitignore, README.md, Dockerfile
└── requirements.txt               # Legacy dependency format

# Feature-based organization (larger apps): myapp/{users/, orders/, common/}{models.py, views.py, services.py}
```

## 2. Dependency Management & Configuration

```python
# Virtual environments: venv (python -m venv .venv && source .venv/bin/activate)
# Poetry (recommended): poetry new myproject && poetry install && poetry add requests
# pipenv: pipenv install && pipenv shell

# pyproject.toml - Modern standard (replaces setup.py, requirements.txt, tox.ini, etc.)
[build-system]
requires = ["poetry-core>=1.0.0"]; build-backend = "poetry.core.masonry.api"
[tool.poetry]
name = "mypackage"; version = "1.0.0"; description = "Sample Python package"
authors = ["Your Name <you@example.com>"]; packages = [{include = "mypackage", from = "src"}]
[tool.poetry.dependencies]
python = "^3.10"; requests = "^2.28.0"; pydantic = "^1.10.0"
[tool.poetry.group.dev.dependencies]
pytest = "^7.0.0"; black = "^22.0.0"; isort = "^5.10.0"; mypy = "^1.0.0"; pre-commit = "^2.20.0"
[tool.black]
line-length = 88; target-version = ['py310']
[tool.isort]
profile = "black"; multi_line_output = 3
[tool.mypy]
python_version = "3.10"; warn_return_any = true; disallow_untyped_defs = true
[tool.pytest.ini_options]
testpaths = ["tests"]; addopts = "--cov=src --cov-report=html --cov-report=term-missing"

# requirements.txt (legacy): requests==2.28.2, pydantic==1.10.7
# requirements-dev.txt: -r requirements.txt, pytest==7.2.2, black==23.1.0

# Configuration management
# .env.example: DATABASE_URL=postgresql://user:pass@localhost/db, SECRET_KEY=key, DEBUG=True, LOG_LEVEL=INFO
from pydantic import BaseSettings; import os; from dataclasses import dataclass

class Settings(BaseSettings):
    database_url: str; secret_key: str; debug: bool = False; log_level: str = "INFO"
    class Config: env_file = ".env"; env_file_encoding = "utf-8"
settings = Settings()

@dataclass  # Alternative dataclass approach
class AppConfig:
    debug: bool = os.getenv("DEBUG", "false").lower() == "true"
    secret_key: str = os.getenv("SECRET_KEY", "")
    database_url: str = os.getenv("DATABASE_URL", "")
    log_level: str = os.getenv("LOG_LEVEL", "INFO")
config = AppConfig()
```

## 3. Development Tools, CI/CD & Distribution

```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v4.4.0
    hooks: [trailing-whitespace, end-of-file-fixer, check-yaml]
  - repo: https://github.com/psf/black
    rev: 23.1.0
    hooks: [black]
  - repo: https://github.com/pycqa/isort
    rev: 5.12.0
    hooks: [isort]
  - repo: https://github.com/pre-commit/mirrors-mypy
    rev: v1.1.1
    hooks: [{id: mypy, additional_dependencies: [types-requests]}]

# .github/workflows/test.yml
name: Tests
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    strategy: {matrix: {python-version: ["3.10", "3.11"]}}
    steps:
    - uses: actions/checkout@v3
    - uses: actions/setup-python@v4
      with: {python-version: '${{ matrix.python-version }}'}
    - run: |
        pip install --upgrade pip && pip install -r requirements.txt -r requirements-dev.txt
        pytest --cov=src --cov-report=xml
    - uses: codecov/codecov-action@v3
```

```python
# scripts/setup_dev.py - Development environment setup
import subprocess, sys; from pathlib import Path
def run_command(cmd: str): 
    try: subprocess.run(cmd, shell=True, check=True)
    except subprocess.CalledProcessError: print(f"Error: {cmd}"); sys.exit(1)
def setup_development_environment():
    print("Setting up development environment...")
    run_command("pre-commit install")
    if not Path(".env").exists() and Path(".env.example").exists(): run_command("cp .env.example .env")
    print("Complete!")
if __name__ == "__main__": setup_development_environment()

# setup.py (legacy distribution)
from setuptools import setup, find_packages
setup(
    name="mypackage", version="1.0.0", author="Your Name", author_email="you@example.com",
    packages=find_packages(where="src"), package_dir={"": "src"},
    install_requires=["requests>=2.28.0", "pydantic>=1.10.0"],
    extras_require={"dev": ["pytest>=7.0.0", "black>=22.0.0"]}, python_requires=">=3.10"
)
```

```dockerfile
# Dockerfile - Container setup
FROM python:3.10-slim
WORKDIR /app
RUN apt-get update && apt-get install -y build-essential && rm -rf /var/lib/apt/lists/*
COPY requirements.txt pyproject.toml poetry.lock ./
RUN pip install --no-cache-dir -r requirements.txt
COPY src/ ./src/
RUN pip install -e .
RUN useradd --create-home --shell /bin/bash app
USER app
EXPOSE 8000
CMD ["python", "-m", "mypackage"]
```

## 4. Best Practices & Anti-Patterns

### ✅ Required Patterns
- **Src layout**: Use `src/packagename/` to prevent accidental imports, enforce proper package installation
- **Virtual environments**: Always use venv/poetry/pipenv for dependency isolation  
- **pyproject.toml**: Use modern config format instead of setup.py for new projects
- **Environment variables**: Use .env files and pydantic BaseSettings for configuration
- **Feature organization**: Organize larger apps by business domain/features
- **Dependency pinning**: Pin exact versions in requirements.txt, ranges in pyproject.toml
- **Pre-commit hooks**: Automated code formatting (black, isort) and linting (mypy)
- **Separation**: Keep dev/test/prod dependencies separate
- **Documentation**: Comprehensive README.md and API docs

### ❌ Anti-Patterns
- **Root mixing**: Don't mix source code with config files in root directory
- **No virtual environments**: Never install packages globally
- **Hardcoded config**: Don't hardcode values, use environment variables
- **Version chaos**: Don't ignore dependency versions
- **Monolithic structure**: Don't put all code in single module (large apps)
- **Parent imports**: Don't import from parent dirs without proper package structure
- **Mixed dependencies**: Don't mix dev and production dependencies

### Project Structure Decision Matrix & Commands
```python
# Small library/tool: Flat layout + setup.py/pyproject.toml
# Medium application: Src layout + feature modules  
# Large enterprise: Src layout + feature-based organization + microservices
# Package distribution: Always src layout + pyproject.toml
# Quick prototype: Flat acceptable, migrate to src when publishing

# Poetry commands (recommended)
poetry new myproject && cd myproject     # Create project
poetry add requests fastapi              # Add dependencies
poetry add --group dev pytest black     # Add dev dependencies  
poetry install                          # Install all deps
poetry run python -m mypackage          # Run in venv
poetry build && poetry publish          # Build/publish

# pip alternative
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt && pip install -e .
```

### Common Patterns
- **Small projects**: flat layout, requirements.txt, basic pre-commit
- **Medium projects**: src layout, pyproject.toml, full dev toolchain
- **Large projects**: feature-based organization, microservice architecture
- **Libraries**: src layout, comprehensive testing, documentation
- **Applications**: feature organization, environment configs, Docker

---

## Cross-References
- **python-coding.md** - Code organization and import guidelines
- **python-testing-suites.md** - Test organization and structure  
- **documentation.md** - README and project documentation standards
- **python-frameworks.md** - Framework-specific project patterns
