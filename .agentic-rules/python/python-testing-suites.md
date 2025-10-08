---
globs: ["*.py", "**/test_*.py", "**/*_test.py"]
---

# Python Testing Suite Guidelines

These conventions ensure consistent, reliable and readable tests for Python projects on Fury PaaS.

---

## General Rules
- Use **pytest** as the primary testing framework; fallback to **unittest** when required.
- Write **parameterized tests** using `@pytest.mark.parametrize` for multiple input scenarios.
- Use **fixtures** for setup and teardown operations instead of class-based setUp/tearDown.
- Implement **test classes** when grouping related tests; use descriptive class names.
- Run tests with **coverage** reporting (`pytest --cov`) locally before committing.
- **Do not** introduce business logic or complex branching inside tests—create additional test cases instead.
- **Do not** use global variables or shared mutable state across tests.
- Use **`pytest-xdist`** for parallel test execution when tests are independent.

## Test Structure & Naming
- Follow **AAA pattern** (Arrange, Act, Assert) for test organization.
- Use descriptive test names following `test_<function>_<condition>_<expected_outcome>` pattern.
- Group tests by functionality using **test classes** with descriptive names.
- Place test files in **`tests/`** directory or alongside source files with `test_` prefix.
- Mirror source code structure in test directory organization.

## Fixtures & Setup
- Use **pytest fixtures** for reusable test data and setup.
- Implement **`scope`** parameter for fixtures (`function`, `class`, `module`, `session`).
- Use **`conftest.py`** for shared fixtures across multiple test files.
- Prefer **factory fixtures** over static data for complex test scenarios.
- Use **`tmp_path`** fixture for temporary file operations.

## Mocking & Test Doubles
- Use **`unittest.mock`** or **`pytest-mock`** for mocking external dependencies.
- Mock at the **boundary** of your system under test.
- Use **`patch`** decorator for method-level mocking.
- Prefer **dependency injection** to make code more testable.
- Use **`MagicMock`** for complex object mocking.
- Avoid **`mock.ANY`**—use specific expected values when possible.

## Assertions & Error Testing
- Use **pytest assertions** (`assert`) over unittest assertions for better error messages.
- Use **`pytest.raises()`** for testing expected exceptions.
- Use **`pytest.warns()`** for testing expected warnings.
- Implement **custom assertion helpers** for complex domain-specific checks.
- Test **both success and failure scenarios** for each function.

## Coverage & Quality
- Aim for **≥90% code coverage** on critical business logic.
- Use **`pytest-cov`** for coverage reporting.
- Exclude **test files** and **configuration files** from coverage calculations.
- Focus on **meaningful tests** rather than coverage percentage.
- Use **mutation testing** (`mutmut`) for testing test quality.

## Example Test Structure
```python
import pytest
from unittest.mock import Mock, patch
from myapp.services import UserService
from myapp.models import User


class TestUserService:
    """Test suite for UserService functionality."""
    
    @pytest.fixture
    def mock_database(self):
        """Mock database connection for testing."""
        return Mock()
    
    @pytest.fixture
    def user_service(self, mock_database):
        """Create UserService instance with mocked dependencies."""
        return UserService(database=mock_database)
    
    def test_create_user_success(self, user_service, mock_database):
        """Test successful user creation."""
        # Arrange
        user_data = {"name": "Alice", "email": "alice@example.com"}
        mock_database.save.return_value = True
        
        # Act
        result = user_service.create_user(user_data)
        
        # Assert
        assert result is True
        mock_database.save.assert_called_once_with(user_data)
    
    @pytest.mark.parametrize("invalid_data,expected_error", [
        ({"name": ""}, ValueError),
        ({"email": "invalid"}, ValueError),
        ({}, KeyError),
    ])
    def test_create_user_validation_errors(self, user_service, invalid_data, expected_error):
        """Test user creation with invalid data."""
        with pytest.raises(expected_error):
            user_service.create_user(invalid_data)
    
    @patch('myapp.services.external_api_call')
    def test_create_user_external_api_failure(self, mock_api, user_service):
        """Test user creation when external API fails."""
        # Arrange
        mock_api.side_effect = ConnectionError("API unavailable")
        user_data = {"name": "Bob", "email": "bob@example.com"}
        
        # Act & Assert
        with pytest.raises(ConnectionError):
            user_service.create_user(user_data)
```

## Async Testing
- Use **`pytest-asyncio`** for testing async functions.
- Mark async tests with **`@pytest.mark.asyncio`**.
- Use **`AsyncMock`** for mocking async functions.
- Test **async context managers** and **async generators** appropriately.

## Integration Testing
- Use **`pytest-django`** for Django integration tests.
- Use **`pytest-flask`** for Flask integration tests.
- Use **`testcontainers`** for database integration tests.
- Implement **separate test databases** for isolation.
- Use **transactions** for test data cleanup.

## Performance Testing
- Use **`pytest-benchmark`** for performance testing.
- Test **memory usage** with **`memory_profiler`**.
- Use **`pytest-timeout`** to prevent hanging tests.
- Implement **load testing** with **`locust`** for web applications.

## Test Data Management
- Use **factory patterns** for test data creation.
- Implement **`Factory Boy`** for Django model factories.
- Use **`faker`** for generating realistic test data.
- Create **minimal test data** focused on the test scenario.
- Avoid **shared test data** across unrelated tests.

## CI/CD Integration
- Run tests in **multiple Python versions** using **`tox`**.
- Use **`pytest-html`** for HTML test reports.
- Implement **`pytest-xdist`** for parallel test execution.
- Use **`pytest-cache`** for faster test reruns.
- Generate **JUnit XML** reports for CI integration.
- Enforce **static analysis & security gates** in the pipeline:
  - `ruff check` for style and quality
  - `flake8` (if ruff is unavailable)
  - `mypy --strict` for type safety
  - `bandit -r src` for security lint
  - `safety check --full-report` or **`pip-audit`** for vulnerable packages
  - Coverage gate: `pytest --cov --cov-fail-under=90`
- Block merge on any failing step; replicate locally via **pre-commit** hooks.

## Anti-Patterns to Avoid
1. **Tests that depend on external systems** (databases, APIs) without mocking.
2. **Shared mutable state** between tests.
3. **Over-mocking** internal implementation details.
4. **Testing implementation** instead of behavior.
5. **Ignoring test isolation** by reusing objects across tests.
6. **Complex test setup** that obscures the test intent.
7. **Testing multiple concerns** in a single test function.

---

## Cross-References
- *python-coding.md* – code quality and type hints for testable code
- *python-project-structure.md* – test organization and configuration
- *documentation.md* – documenting test behavior and requirements
- *python-frameworks.md* – framework-specific testing patterns

- *python-coding.md* – code quality and type hints for testable code
- *python-project-structure.md* – test organization and configuration
- *documentation.md* – documenting test behavior and requirements
- *python-frameworks.md* – framework-specific testing patterns
