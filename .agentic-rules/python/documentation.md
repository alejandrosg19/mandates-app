# Python Documentation Guidelines

Standards for Python docstrings, type annotations, and supplementary documentation for projects on Fury PaaS.

---

## 1. Docstring Standards & Type Annotations

```python
# Google-style docstrings (primary), NumPy-style (alternative). Document all public modules, classes, functions, methods.
# Focus on "what" and "why", include usage examples for complex functions, use triple-quoted strings immediately after definition.

def calculate_user_score(user_id: int, include_bonus: bool = False) -> float:
    """Calculate the total score for a user.
    
    Computes user score based on activities and optionally includes bonus points from special events.
    
    Args:
        user_id: Unique identifier for the user.
        include_bonus: Whether to include bonus points. Defaults to False.
    
    Returns:
        Calculated score as floating-point number.
    
    Raises:
        ValueError: If user_id not found in database.
        DatabaseError: If issue accessing user data.
    
    Example:
        >>> calculate_user_score(123, include_bonus=True)
        85.5
    """
    pass

# Type annotations as primary documentation, supplement complex types with docstring explanations
from typing import Dict, List, Optional, Union, Protocol, TypedDict

class UserRepository(Protocol):
    """Interface for user data access."""
    def get_user(self, user_id: int) -> Optional[User]: """Retrieve user by ID.""" ...
    def list_users(self, limit: int = 10) -> List[User]: """List users with limit.""" ...

def process_user_data(data: Dict[str, Union[str, int]], options: Optional[ProcessingOptions] = None) -> ProcessingResult:
    """Process user data with optional configuration."""
    pass
```

## 2. Module & Package Documentation

```python
"""User management utilities for the application.

Provides functions and classes for handling user accounts, authentication, and user-related business logic.

Example:
    >>> from myapp.users import UserService
    >>> service = UserService()
    >>> user = service.create_user("alice@example.com")

Attributes:
    DEFAULT_PAGE_SIZE (int): Default number of users per page.
    MAX_USERNAME_LENGTH (int): Maximum allowed username length.
"""

__version__ = "1.0.0"; __author__ = "Development Team"; __all__ = ["UserService", "User", "UserRepository"]

# Package documentation in __init__.py files, use __all__ lists for public APIs, include version/author when appropriate
```

## 3. README Documentation Template

```markdown
# Project Name
Brief description of project purpose and main functionality.

## Installation
```bash
pip install package-name  # or poetry add package-name
```

## Quick Start
```python
from package_name import MainClass
instance = MainClass(); result = instance.do_something()
```

## API Reference
### Core Classes
- `MainClass`: Main functionality class
  - `method_name(param)`: Description of what it does
  - `another_method()`: Description

### Configuration
Environment variables: `APP_ENV` (default: "development"), `DATABASE_URL` (database connection)

## Development
```bash
poetry install && poetry run pytest  # Setup and test
```

## Contributing & License
[Guidelines for contributing] [License information]
```

## 4. API Documentation & Tools

```python
# Sphinx configuration for comprehensive documentation
# conf.py
extensions = ['sphinx.ext.autodoc', 'sphinx.ext.viewcode', 'sphinx.ext.napoleon', 'sphinx.ext.intersphinx', 'sphinx.ext.todo']
napoleon_google_docstring = True; napoleon_numpy_docstring = True; napoleon_include_init_with_doc = False

# Use OpenAPI/Swagger for REST APIs, mkdocs for Markdown-based sites, include request/response examples, version alongside code
# FastAPI: Leverage automatic OpenAPI generation from type hints
# Django: Docstrings for models, views, managers
# Flask: Document routes, request/response formats, error handling
# Pydantic: Model docstrings and field descriptions
```

## 5. Code Comments & Testing Documentation

```python
# Use inline comments sparingly, focus on "why" not "what", document magic numbers and business rules
# TODO: Implement caching for user queries (Issue #123)
# FIXME: Handle edge case when user has no permissions (Issue #456)

EDIT_TIME_LIMIT = 24 * 60 * 60  # Business rule: Users can only edit posts within 24 hours
users = []  # type: List[Dict[str, Union[str, int]]]  # Type comments for complex situations

def test_user_creation_with_invalid_email():
    """Test that user creation fails with invalid email format.
    
    Ensures email validation logic properly rejects invalid formats and raises appropriate exceptions with helpful messages.
    """
    pass

# Document test scenarios, expected behaviors, use docstrings in test functions, explain data setup and mock expectations
```

## 6. Automated Documentation & Hygiene

```yaml
# .pre-commit-config.yaml - Automated validation tools
repos:
  - repo: https://github.com/psf/black
    rev: 22.3.0
    hooks: [black]  # Consistent code formatting
  - repo: https://github.com/pycqa/isort
    rev: 5.10.1
    hooks: [isort]  # Import organization
  - repo: https://github.com/pycqa/pydocstyle
    rev: 6.1.1
    hooks: [pydocstyle]  # Docstring style validation
# Use mypy for type checking, interrogate for docstring coverage measurement
```

```python
# Documentation hygiene principles
# ✅ Required practices:
# - Keep documentation up-to-date with code changes
# - Remove outdated comments and stale TODOs
# - Review documentation as part of code review process
# - Use automated tools to validate documentation completeness
# - Link to external resources when referencing third-party libraries

# Tools integration: black (formatting), isort (imports), mypy (type checking), pydocstyle (docstring style), interrogate (coverage)
```

## 7. Documentation Standards & Anti-Patterns

### ✅ Required Documentation Patterns
- **Docstring Format**: Google-style primary, NumPy-style alternative, all public APIs documented
- **Type Annotations**: Use as primary documentation, supplement complex types with explanations
- **Module Documentation**: Module-level docstrings, package purpose in `__init__.py`, `__all__` for public APIs
- **README Structure**: Installation, quick start, API reference, configuration, development setup
- **API Documentation**: OpenAPI/Swagger for REST, Sphinx for comprehensive, mkdocs for Markdown sites
- **Code Comments**: Focus on "why" not "what", document business rules and magic numbers
- **Testing**: Document scenarios and behaviors, explain complex test cases and data setup
- **Automated Tools**: black, isort, mypy, pydocstyle, interrogate for validation and consistency

### ❌ Documentation Anti-Patterns
- **Redundant docstrings**: Don't repeat function names without adding value
- **Outdated documentation**: Don't let docs drift from current implementation
- **Over-documenting**: Don't document obvious or trivial functionality excessively  
- **Missing examples**: Don't skip usage examples for complex functions or classes
- **Inconsistent formats**: Don't mix docstring styles within same project
- **Implementation details**: Don't document "how" instead of "what" and "why"
- **Ignoring type hints**: Don't use verbose parameter descriptions when type hints suffice
- **Stale comments**: Don't leave outdated TODOs and comments in production code

### Documentation Decision Matrix
```python
# Simple functions: Type hints + brief docstring
# Complex functions: Type hints + detailed docstring + examples  
# Public APIs: Full Google-style docstrings + type annotations + examples
# Internal utilities: Type hints + minimal docstring
# Classes: Class docstring + method docstrings + usage examples
# Modules: Module docstring + __all__ + package documentation
```

### Framework-Specific Documentation
```python
# Django: Model/view/manager docstrings + admin documentation
# FastAPI: Automatic OpenAPI from type hints + response models + examples
# Flask: Route documentation + request/response formats + error handling
# Pydantic: Model docstrings + field descriptions + validation examples
# CLI tools: Command docstrings + argument descriptions + usage examples
# Libraries: Comprehensive API docs + tutorials + migration guides
```

### Automation & Validation Setup
```bash
# Complete documentation toolchain setup
pip install black isort mypy pydocstyle interrogate sphinx
pre-commit install  # Automated validation on commit
sphinx-build -b html docs/ docs/_build/  # Generate documentation
interrogate --config pyproject.toml  # Check docstring coverage
mypy . --strict  # Validate type annotations
```

---

## Cross-References
- **python-coding.md** - Code quality and type hints implementation
- **python-project-structure.md** - Package organization and README standards  
- **python-frameworks.md** - Framework-specific documentation patterns

- *python-coding.md* – code quality and type hints
- *python-project-structure.md* – package organization and README standards
- *python-frameworks.md* – framework-specific documentation patterns
