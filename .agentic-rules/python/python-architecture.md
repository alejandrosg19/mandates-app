---
globs: ["*.py"]
alwaysApply: true
---

# Python Architecture Guidelines (Clean / Hexagonal)

Defines package boundaries, import directions and dependency inversion rules for maintainable services on Fury PaaS.
---

## 1. Layer Definitions
| Layer | Purpose | Allowed Dependencies |
|-------|---------|----------------------|
| `domain` | Pure business logic, entities, value objects, interfaces (ports) | Standard lib, same layer |
| `application` | Use-cases, services orchestrating domain objects | `domain`, std lib |
| `interfaces` (`api`, `cli`, etc.) | Framework adapters exposing application | `application`, `domain` |
| `infrastructure` | DB, cache, messaging, external APIs | `domain` (via interfaces), std lib, third-party |

#### Visual
```
domain <-- application <-- interfaces
          ↖------------ infrastructure
```

## 2. Import Rules
| Importing Package | May Import | Must NOT Import |
|-------------------|-----------|-----------------|
| `domain.*` | std lib | `infrastructure.*`, frameworks |
| `application.*` | `domain.*` | frameworks |
| `interfaces.*` | `application.*`, `domain.*`, frameworks | `infrastructure.*` directly |
| `infrastructure.*` | third-party libs | `interfaces.*` |

Violation detection: use **flake8-banned-imports** or **import-linter**.

## 3. Example `src/` Layout
```
src/
├── domain/
│   ├── __init__.py
│   ├── models.py
│   └── ports.py
├── application/
│   ├── __init__.py
│   └── services.py
├── interfaces/
│   ├── api/
│   │   └── http.py
│   └── cli/
│       └── main.py
└── infrastructure/
    ├── db/
    │   └── repository.py
    └── messaging/
        └── publisher.py
```

## 4. Dependency Inversion Example
```python
# domain/ports.py
from typing import Protocol, Iterable

class UserRepo(Protocol):
    def save(self, user: "User") -> None: ...
    def list(self) -> Iterable["User"]: ...

# application/services.py
class UserService:
    def __init__(self, repo: UserRepo):
        self.repo = repo

    def create_user(self, data: dict) -> None:
        # validate + call repo
        ...
```

Infrastructure packages implement `UserRepo` and are wired at runtime by interfaces.

## 5. Enforcement Tools
- **flake8-banned-imports** for forbidden imports.
- **import-linter** (`lint-import-cycles`) to ensure acyclic dependency graph.
- Pipeline fails if rules are violated.

## 6. Testing Strategy
- Unit tests mock **ports** to isolate `application` layer.
- Integration tests live under `tests/integration/` and leverage Docker Compose / Testcontainers for infrastructure.

## 7. Anti-Patterns
1. Importing Django/SQLAlchemy in `domain` models.
2. Fat `views.py` mixing business rules, ORM and HTTP details.
3. Circular imports due to bidirectional references.
4. Reaching directly into `infrastructure` from `application` for “quick fix”.
5. Global mutable singletons for cross-layer state.

---

## Cross-References
- *python-project-structure.md* – directory layout standards.
- *python-coding.md* – import organisation & typing.
- Go counterpart: *.agentic-rules/go/go-pod-architecture.md*.
---
