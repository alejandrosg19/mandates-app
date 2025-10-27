---
globs: ["**/*.py"]
alwaysApply: true
---

# Python Coding Guidelines

General coding rules for Python projects on Fury PaaS, emphasizing modern Python 3.10+ features and best practices.

---

## 1. Code Quality & Style
- Follow **PEP 8** styling conventions; use `black` for automatic formatting.
- Use **type hints** for all function signatures, class attributes, and complex variables.
- Prefer `pathlib.Path` over `os.path` for file system operations.
- **Naming conventions**:
  - Use `snake_case` for variables, functions, and modules.
  - Use `PascalCase` for classes and exceptions.
  - Use `UPPER_CASE` for constants.
  - Use descriptive names; avoid abbreviations except common ones (ID, URL, API).
- **Function guidelines**:
  - Keep functions ≤ 25 lines for complexity management.
  - Maximum 5 parameters; use dataclasses or dictionaries for complex inputs.
  - Use keyword-only arguments (`*,`) for functions with >3 parameters.
  - Extract reusable logic into separate functions; avoid single-use nested functions.

## 2. Modern Python Features
- Use **f-strings** for string formatting over `.format()` or `%` formatting.
- Leverage **dataclasses** for simple data containers instead of regular classes.
- Use **Enum** for constants with related values.
- Implement **context managers** (`with` statements) for resource management.
- Use **match statements** (Python 3.10+) for complex conditional logic.
- Prefer **pathlib** over string manipulation for file paths.

## 3. Type Hints & Annotations
- Use `from __future__ import annotations` for forward references.
- Leverage `Union`, `Optional`, `Dict`, `List` from `typing` module.
- Use `Protocol` for structural typing and duck typing.
- Implement `TypedDict` for dictionary structures with known keys.
- Use `Generic` and `TypeVar` for generic classes and functions.
- Avoid `Any` unless absolutely necessary; use `object` or more specific types.

## 4. Collections & Data Structures
- Use **list comprehensions** over loops for simple transformations.
- Prefer **generator expressions** for large datasets to save memory.
- Use **set comprehensions** for unique collections.
- Choose appropriate data structures:
  - `list` for ordered, mutable sequences
  - `tuple` for immutable sequences
  - `set` for unique elements
  - `dict` for key-value mappings
  - `collections.defaultdict` for dictionaries with default values
  - `collections.Counter` for counting operations

## 5. Exception Handling
- Use **specific exception types** instead of bare `except:`.
- Always preserve stack traces with `raise ... from e` when re-raising.
- Create **custom exceptions** for domain-specific errors.
- Use `finally` blocks for cleanup or context managers when appropriate.
- Log exceptions with full context at the handling boundary.

## 6. Immutability & Data Integrity
- Use **frozen dataclasses** for immutable data structures.
- Prefer **tuples** over lists for fixed-size, immutable sequences.
- Use **NamedTuple** for simple, immutable data containers.
- Implement **properties** with setters for validation.
- Return **copies** of mutable internal state when exposing it.

## 7. Concurrency & Asynchronous Programming
- Use **asyncio** for I/O-bound concurrency.
- Use **threading** for CPU-bound tasks requiring parallel execution.
- Use **multiprocessing** for CPU-intensive tasks to bypass GIL.
- Implement **async context managers** for asynchronous resource management.
- Use **asyncio.gather()** for concurrent async operations.
- Always handle **CancelledError** in async functions.
- Use **asyncio.create_task()** for fire-and-forget operations.

## 8. Memory Management & Performance
- Use **generators** for processing large datasets to avoid memory issues.
- Implement **`__slots__`** for classes with many instances.
- Use **`sys.intern()`** for string interning when beneficial.
- Profile with **cProfile** and **memory_profiler** before optimizing.
- Use **`functools.lru_cache`** for expensive, pure functions.
- Prefer **`collections.deque`** for frequent append/pop operations.

## 9. Import Organization
- Group imports following **PEP 8** order:
  1. Standard library imports
  2. Third-party library imports
  3. Local application imports
- Use **absolute imports** over relative imports.
- Sort imports alphabetically within groups.
- Use **`isort`** tool for automatic import sorting.
- Avoid **`import *`** statements.

## 10. Error Prevention & Debugging
- Use **assertions** for development-time checks, not runtime validation.
- Implement **logging** with appropriate levels (DEBUG, INFO, WARNING, ERROR, CRITICAL) following Fury logging standards.
- Use **`pdb`** or **`ipdb`** for interactive debugging.
- Implement **`__repr__`** methods for better debugging experience.
- Use **`pytest-xdist`** for parallel test execution.

## 11. Code Organization
- Keep **modules** focused on a single responsibility.
- Use **`__init__.py`** files to control package public API.
- Implement **`__all__`** lists to explicitly define public interfaces.
- Group related functionality into **packages**.
- Use **relative imports** within packages when appropriate.

## 12. Documentation & Comments
- Write **docstrings** for all public functions, classes, and modules.
- Use **type hints** as primary documentation for parameters and return values.
- Keep **inline comments** concise and focused on "why" not "what".
- Use **TODO/FIXME** comments with issue tracking references.

## 13. Testing Integration
- Write **testable code** by avoiding global state and hard dependencies.
- Use **dependency injection** for better testability.
- Implement **`pytest` fixtures** for test data and setup.
- Use **`mock`** library for isolating units under test.
- Aim for **>90% code coverage** on critical paths.

## 14. Security Considerations
- **Validate all inputs** from external sources.
- Use **`secrets`** module for cryptographically secure random values.
- Implement **SQL parameterization** to prevent injection attacks.
- Use **`pathlib.Path.resolve()`** to prevent path traversal attacks.
- Never log **sensitive information** (passwords, tokens, keys).

## Error Handling Patterns
- Create a **domain-specific exception hierarchy** deriving from `Exception` (e.g. `AppError → ValidationError, NotFoundError, PermissionError`).
- **Raise, don’t return**: use exceptions to represent exceptional flow; avoid magic return codes.
- Preserve stack traces with `raise SomeError(...) from e` when re-raising to add context.
- **Log once** at the boundary where context is complete; re-raisers should not log again.
- Map known exceptions to HTTP status codes in frameworks (FastAPI/Django REST):
  - `ValidationError` → 422 Unprocessable Entity
  - `NotFoundError` → 404 Not Found
  - `PermissionError` → 403 Forbidden
- Prefer the **EAFP** (Easier to Ask Forgiveness than Permission) style in Python, but catch only specific exception types.
- In async code, always handle `asyncio.CancelledError`.
- From Python 3.11, leverage **`ExceptionGroup`** for aggregated errors in concurrent tasks.

## 15. Anti-Patterns to Avoid
1. Using **mutable default arguments** in function definitions.
2. Mixing **tabs and spaces** for indentation.
3. Using **`eval()`** or **`exec()`** with untrusted input.
4. Ignoring **return values** from functions that can fail.
5. Using **`except Exception:`** without specific handling.
6. **Circular imports** between modules.
7. **Global variables** for state management.
8. Using **`is`** for value comparison instead of **`==`**.

---

## Cross-References
- *python-testing-suites.md* – testing conventions and patterns
- *python-project-structure.md* – package organization and dependencies
- *documentation.md* – docstring standards and documentation guidelines
- *python-frameworks.md* – framework-specific implementations
- *python-logging.md* – Fury structured logging standards
