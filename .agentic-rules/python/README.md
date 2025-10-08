# Python Rule Set – Usage Guide

This directory contains **modular rule files (`.md`)** that extend AI coding assistants (e.g. Cursor, Windsurf) with Python-specific guidance for different aspects of development on Fury PaaS.

> **Important:** Do **not** enable *Always On* for every rule at the same time. Large rule sets increase context size, slow completions and may dilute relevance. Activate only what you need for the task at hand.

---

## 1. Available Rules
| File | Purpose |
|------|---------|
| `python-coding.md` | Core Python coding guidelines, PEP 8, type hints, performance patterns |
| `python-testing-suites.md` | Testing conventions with pytest/unittest, mocking, fixtures, coverage |
| `documentation.md` | Docstring standards, type annotations, README templates, API documentation |
| `python-project-structure.md` | Package organization, virtual environments, dependency management |
| `python-frameworks.md` | Django, FastAPI, Flask best practices and framework-agnostic principles |
| `python-security-patterns-rules_v1.md` | Security patterns, vulnerability prevention, secure coding practices |
| `python-logging.md` | Fury structured logging with structlog, loguru, and correlation IDs |
| `python-observability.md` | OpenTelemetry tracing, Prometheus metrics, health checks |
| `python-performance.md` | Performance optimization, profiling, memory management, concurrency |
| `python-architecture.md` | Layered architecture, import policies and dependency inversion |

---

## 2. Applying the Rules
Refer to the **root README** for IDE-specific setup instructions (Cursor, Windsurf). Enable Python rules selectively from your IDE's rule panel to avoid excessive context.

---

## 3. Recommended Activation Patterns
| Scenario | Recommended Rules | Notes |
|----------|-------------------|-------|
| Implementing a new feature | `python-coding`, `python-project-structure`, `python-architecture` | Add `python-frameworks` for web services |
| Writing/Updating docs | `documentation`, `python-coding` | Disable heavy framework rules to save context |
| Creating or refactoring tests | `python-testing-suites`, `python-coding` | Focus on testing patterns and code quality |
| Project setup/restructuring | `python-project-structure`, `python-coding`, `python-architecture` | Essential for proper organization |
| Web API development | `python-frameworks`, `python-coding`, `documentation` | Add security rules for production APIs |
| Security review/hardening | `python-security-patterns-rules_v1`, `python-coding` | Focus on security patterns and practices |
| Performance optimization | `python-performance`, `python-coding`, `python-observability` | Monitor and optimize critical paths |
| Production deployment | `python-logging`, `python-observability`, `python-performance` | Essential for production monitoring |

---

## 4. Tips for Optimal Use
1. **Be selective** – load only the rules relevant to the current task.
2. **Refresh context** – after finishing a task, disable unneeded rules to avoid stale guidance.
3. **Watch token limits** – each rule consumes context window. Too many rules may truncate code or user prompts.
4. **Iterative enabling** – start with core rules (`python-coding`) and enable others temporarily when you reach their scope.
5. **Keep rules updated** – if you enhance a rule, commit the change and reload it in your IDE.
6. **Follow PEP standards** – Python has well-established conventions; these rules complement them.
7. **Know framework limits** – AI assistants may hallucinate APIs; cross-check with actual documentation, especially for newer framework versions.

---

## 5. Python-Specific Considerations
- **Python version**: Rules target Python 3.10+ with emphasis on modern features (type hints, match statements, etc.)
- **Virtual environments**: Always work within isolated environments
- **Dependency management**: Support for pip, poetry, and pipenv workflows
- **Type checking**: Integration with mypy, pyright, and other type checkers
- **Code formatting**: Black, isort, and ruff integration
- **Testing**: pytest-first approach with unittest fallback

---

## 6. Feedback & Contributions
Feel free to improve rules or propose new ones. Follow the idioms already present and submit a pull request. When adding new rules, consider:
- Alignment with PEP standards
- Framework-agnostic principles where possible
- Clear examples and anti-patterns
- Cross-references to related rules