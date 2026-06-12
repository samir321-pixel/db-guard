# DBGuard - Database Integrity Verification System

A pluggable, framework-agnostic database state verification system that validates actual database state matches expected state after save operations.

## Overview

DBGuard solves the problem of data integrity in database applications by:

1. **Pre-Save**: Developers define expected data before DB operations
2. **Save**: Application performs the database operation
3. **Post-Save**: DBGuard automatically verifies that actual state matches expectations
4. **Validation**: If mismatch detected, either raise error (STRICT) or log warning (WARN)

## Key Features

- ✅ **Framework-Agnostic Core Logic** - Works with Django, Flask, FastAPI, etc.
- ✅ **Configuration-Driven** - Single `.db_guard` file for settings
- ✅ **SOLID Principles** - Clean separation of concerns
- ✅ **Extensible Architecture** - Easy to add support for new frameworks
- ✅ **PostgreSQL Support** - Currently supports PostgreSQL
- ✅ **Type-Safe** - Full type annotations throughout
- ✅ **Pip-Installable** - Professional package structure

## Project Structure

```
dbguard/
├── core/                          # Core verification logic
│   ├── exception.py              # All custom exceptions
│   ├── state_validator.py        # State validation engine
│   └── __init__.py
│
├── database/                      # Database abstraction layer
│   ├── base.py                   # Abstract DatabaseExecutor interface
│   └── __init__.py
│
├── databases/                     # Concrete database implementations
│   └── postgres/
│       ├── connection.py         # PostgreSQL connection management
│       ├── executor.py           # PostgreSQL query executor
│       └── __init__.py
│
├── integrations/                  # Framework-specific integrations
│   ├── base.py                   # Abstract FrameworkIntegration interface
│   ├── django/
│   │   ├── integration.py        # Django-specific implementation
│   │   └── __init__.py
│   └── __init__.py
│
├── guard/                         # Guard orchestrator
│   ├── orchestrator.py           # Main DBGuard class
│   └── __init__.py
│
├── config_loader/                 # Configuration management
│   ├── config_loader.py
│   ├── error_codes/
│   │   └── config_load_error_code.py
│   └── __init__.py
│
├── __init__.py                    # Package entry point
└── version.py                     # Version info
```

## Architecture Principles

### 1. **SOLID Principles**

- **Single Responsibility**: Each class has one reason to change
- **Open/Closed**: Open for extension via abstract base classes
- **Liskov Substitution**: Framework integrations are interchangeable
- **Interface Segregation**: Minimal, focused interfaces
- **Dependency Inversion**: Depends on abstractions, not concretions

### 2. **KISS (Keep It Simple, Stupid)**

- No premature optimization
- Clear naming conventions
- Single purpose methods
- Minimal dependencies

### 3. **DRY (Don't Repeat Yourself)**

- Shared utilities in core module
- Abstract base classes prevent duplication
- Configuration centralization

## Usage Example

### 1. Configure DBGuard

Create `.db_guard` file:

```json
{
  "mode": "STRICT",
  "application": "Django",
  "database": {
    "name": "myapp_db",
    "user": "db_user",
    "password": "secure_password",
    "host": "localhost",
    "port": 5432
  }
}
```

### 2. Set Up Django Integration

```python
from dbguard import DBGuard, DjangoIntegration

# Initialize DBGuard with Django
guard = DBGuard(integration=DjangoIntegration())
```

### 3. Verify After Save

```python
from django.db import transaction

# In your view or model save method
def create_account(request):
    expected_state = {
        'name': 'John Doe',
        'email': 'john@example.com',
        'status': 'active'
    }
    
    account = Account.objects.create(**expected_state)
    
    # Register post-save verification
    transaction.on_commit(lambda: guard.verify_state_after_save(
        table_name='accounts_account',
        primary_key_column='id',
        primary_key_value=account.id,
        expected_state=expected_state,
    ))
    
    return account
```

## Core Components

### StateValidator

Compares expected vs actual database state:

```python
from dbguard.core import StateValidator

result = StateValidator.validate(
    expected_state={'name': 'John', 'age': 30},
    actual_state={'name': 'John', 'age': 30, 'created_at': '2024-01-01'},
    mode="STRICT"
)
```

### DBGuard Orchestrator

Main coordination class:

```python
guard = DBGuard(
    integration=DjangoIntegration(),
    config_path="examples/db_guard_examples/.db_guard"
)

# Verify state
is_valid = guard.verify_state_after_save(
    table_name="users",
    primary_key_column="id",
    primary_key_value=123,
    expected_state={'email': 'user@example.com'},
)
```

### Framework Integrations

Create new integration by implementing `FrameworkIntegration`:

```python
from dbguard.integrations import FrameworkIntegration

class FlaskIntegration(FrameworkIntegration):
    def get_database_config(self, connection_alias="default"):
        # Get config from Flask settings
        pass
    
    def get_dbguard_mode(self):
        # Get mode from Flask settings
        pass
    
    def register_post_save_hook(self, callback):
        # Register post-commit hook
        pass
```

## Database Executors

Support for different databases by implementing `DatabaseExecutor`:

```python
from dbguard.database import DatabaseExecutor

class MySQLExecutor(DatabaseExecutor):
    def fetch_row_by_primary_key(self, table_name, pk_column, pk_value):
        pass
    
    def close(self):
        pass
```

## Error Handling

### Custom Exceptions

```python
from dbguard import (
    StateMismatchError,
    RowNotFoundError,
    ConfigurationError
)

try:
    guard.verify_state_after_save(...)
except StateMismatchError as e:
    print(f"Data mismatch: {e.differences}")
    print(f"Table: {e.table_name}")
except RowNotFoundError as e:
    print(f"Row not found: {e.table_name}")
```

## Configuration (`.db_guard`)

```json
{
  "mode": "STRICT|WARN",
  "application": "Django",
  "database": {
    "name": "database_name",
    "user": "db_user",
    "password": "db_password",
    "host": "localhost",
    "port": 5432
  }
}
```

**All fields are required** - Configuration is strict, no defaults!

## Installation

```bash
pip install db_guard
```

## Modes

- **STRICT**: Raises `StateMismatchError` if state doesn't match (default)
- **WARN**: Logs warning and returns False if state doesn't match

## Development Status

- ✅ Core verification logic
- ✅ Configuration management
- ✅ PostgreSQL support
- ✅ Django integration
- 🚧 Flask support (upcoming)
- 🚧 MySQL support (upcoming)
- 🚧 Async support (upcoming)

## Design Decisions

### Why SOLID?

Clean architecture that scales. Each component is independently testable and replaceable.

### Why Abstract Base Classes?

Ensures consistency across implementations. New integrations/executors must implement required methods.

### Why Strict Configuration?

Eliminates silent failures. All required settings must be explicitly provided.

### Why Post-Commit Verification?

Ensures we verify against committed data, not in-transaction state. Avoids race conditions.

## Contributing

Guidelines for extending DBGuard:

1. Implement abstract interface (FrameworkIntegration or DatabaseExecutor)
2. Follow SOLID principles
3. Add type annotations
4. Include comprehensive docstrings
5. Write unit tests
6. Update this README

## License

MIT License

