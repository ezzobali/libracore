# LibraCore

**A Library Management System built with Python, Streamlit, and Clean Architecture.**

LibraCore is a software engineering portfolio project that demonstrates how to design and build a maintainable application using modern Python practices.

It provides a library management interface for managing books, readers, loans, returns, and overdue items. The project emphasizes domain modeling, separation of concerns, automated testing, and maintainable software design.

## Features

### Book Management
- Create, update, archive, and restore books.
- Browse the book catalogue.
- Search books by title or author.
- Track book availability.
- Support ISBN validation.

### Reader Management
- Register and update readers.
- Archive and restore reader records.
- Browse and search readers.
- Validate and normalize email addresses.

### Loan Management
- Create and manage book loans.
- Process book returns.
- Prevent multiple active loans for the same book.
- Track active and overdue loans.
- View borrowing history by reader or book.

### Dashboard
- View library statistics.
- Monitor active readers and loans.
- Track overdue loans.
- See available books and recent borrowing activity.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12+ | Core programming language |
| Streamlit | User interface |
| SQLAlchemy 2.x | ORM and database access |
| SQLite | Data persistence |
| uv | Dependency and environment management |
| pytest | Automated testing |
| pytest-cov | Test coverage |
| Ruff | Linting and formatting |
| mypy | Static type checking |
| GitHub Actions | Continuous Integration |

## Architecture

LibraCore follows **Clean Architecture** principles, separating business rules from application orchestration, infrastructure, and presentation.

```text
src/libracore/
├── domain/
│   ├── entities/
│   ├── value_objects/
│   ├── services/
│   └── exceptions/
│
├── application/
│   ├── dto/
│   ├── interfaces/
│   ├── exceptions/
│   └── use_cases/
│
├── infrastructure/
│   ├── persistence/
│   └── time/
│
├── presentation/
│   └── streamlit/
│       ├── pages/
│       ├── components/
│       ├── app.py
│       ├── container.py
│       └── dependencies.py
│
├── bootstrap.py
└── config.py
```

### Architectural Principles

- **Domain independence:** Business rules do not depend on frameworks or persistence technologies.
- **Dependency inversion:** Application services rely on interfaces rather than concrete infrastructure implementations.
- **Repository Pattern:** Persistence operations are abstracted behind repository interfaces.
- **Unit of Work:** Database transactions are managed through a dedicated abstraction.
- **Dependency Injection:** Application dependencies are assembled through a central bootstrap mechanism.
- **DTOs:** Data transfer objects separate application results from domain entities.

## Business Rules

The domain layer enforces important library rules:

- A book cannot have more than one active loan.
- A returned loan cannot be returned again.
- The due date must be later than the borrowing date.
- Archived books and readers cannot participate in new loans.
- Overdue status is calculated dynamically using the current date.
- ISBN and email values are validated through dedicated Value Objects.

## Getting Started

### Prerequisites

- Python 3.12 or later
- [uv](https://docs.astral.sh/uv/)
- Git

### Installation

Clone the repository:

```bash
git clone https://github.com/ezzobali/libracore.git
cd libracore
```

Install the project and development dependencies:

```bash
uv sync --locked --all-groups
```

### Run the Application

```bash
uv run streamlit run src/libracore/presentation/streamlit/app.py
```

The application uses SQLite by default and creates its database tables during initialization.

To configure a different database URL, set the `LIBRACORE_DATABASE_URL` environment variable.

## Testing and Code Quality

Run the complete test suite with coverage:

```bash
uv run pytest --cov --cov-report=term-missing
```

Run Ruff linting:

```bash
uv run ruff check .
```

Check code formatting:

```bash
uv run ruff format --check .
```

Run static type checking:

```bash
uv run mypy src
```

## Continuous Integration

GitHub Actions automatically runs the project's quality checks on pushes and pull requests targeting the `main` and `develop` branches.

The CI workflow verifies:

- Dependency installation using the committed lockfile.
- Ruff linting and formatting.
- Strict mypy type checking.
- Automated tests and coverage reporting.

## Engineering Practices

The project is developed with an emphasis on:

- Test-Driven Development (Red – Green – Refactor).
- SOLID principles.
- Clean Architecture.
- Explicit interfaces and dependency injection.
- Automated quality checks.
- Separation of unit and integration tests.
- Conventional Commits and structured Git workflows.

## Project Scope

LibraCore focuses on the core workflows of a single-library management system.

Authentication, notifications, penalties, REST APIs, and multi-user support are outside the current project scope.

## License

No license has been specified yet. All rights are reserved by default until a license is added.