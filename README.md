# 📚 LibraCore

**A professional Library Management System built with Python.**

LibraCore is a portfolio project designed to demonstrate software engineering best practices through a practical library management application.

The project emphasizes clean code, maintainable architecture, domain modeling, and automated testing.

## 🎯 Project Goals

LibraCore aims to demonstrate practical application of:

- **Domain-Driven Design (DDD)** — Modeling the library domain and its business rules.
- **Clean Architecture** — Separating business logic from infrastructure and presentation.
- **SOLID Principles** — Building maintainable and extensible software.
- **Test-Driven Development (TDD)** — Developing features through automated tests.
- **Software Craftsmanship** — Prioritizing code quality, readability, and simplicity.

## ✨ Planned Features

- Book management and search.
- Reader management.
- Book borrowing and returns.
- Book availability tracking.
- Overdue loan monitoring.
- Borrowing history.

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12+ | Core programming language |
| Streamlit | User interface |
| SQLAlchemy 2.x | Database access |
| SQLite | Data persistence |
| uv | Python project and dependency management |
| pytest | Automated testing |
| pytest-cov | Test coverage |
| Ruff | Linting and formatting |
| mypy | Static type checking |
| GitHub Actions | Continuous Integration |

## 🏗️ Architecture

The project follows Clean Architecture principles, organized into four main layers:

```text
src/libracore/
├── domain/           # Business entities and rules
├── application/      # Use cases and interfaces
├── infrastructure/   # Persistence and external adapters
└── presentation/     # Streamlit user interface
```

Each layer has a clearly defined responsibility, with dependencies pointing inward toward the domain.

## 🚀 Getting Started

### Prerequisites

- Python 3.12+
- uv
- Git

### Installation

Clone the repository:

```bash
git clone https://github.com/ezzobali/libracore.git
cd libracore
```

Install project dependencies:

```bash
uv sync --all-groups
```

### Run the application

```bash
uv run streamlit run src/libracore/presentation/streamlit/app.py
```

## 🧪 Quality Checks

Run the automated tests:

```bash
uv run pytest --cov --cov-report=term-missing
```

Run Ruff:

```bash
uv run ruff check .
uv run ruff format --check .
```

Run strict static type checking:

```bash
uv run mypy src
```

## 🗺️ Development Roadmap

- [x] Initial project setup.
- [x] Clean Architecture skeleton.
- [x] Development tools configuration.
- [x] Initial automated test.
- [x] GitHub Actions CI workflow definition.
- [ ] Domain model implementation.
- [ ] Application use cases.
- [ ] SQLite persistence implementation.
- [ ] Streamlit interface.
- [ ] Integration and functional tests.

## 📐 Engineering Principles

LibraCore follows these engineering principles:

- Business rules remain independent of frameworks.
- Dependencies are managed through explicit interfaces.
- Domain logic is tested independently.
- Infrastructure details do not leak into the domain.
- Code quality is continuously verified through automation.

## 📌 Project Status

**Early development — Initial project foundation.**

Features and architecture are being implemented incrementally using a test-driven development approach.

## 📄 License

License to be defined.


## Run the application

```powershell
uv run streamlit run src/libracore/presentation/streamlit/app.py
```
