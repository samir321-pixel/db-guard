# DBGuard - Database Integrity Verification System

[![Python Version](https://img.shields.io/badge/python-3.8%2B-blue)](https://python.org)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![Status](https://img.shields.io/badge/status-Alpha-yellow)](https://github.com/username/db-guard)

A pluggable, framework-agnostic database state verification system that validates actual database state matches expected state after save operations.

## Problem Solved

Ensures database integrity by:
- **Detecting silent data corruption** from ORM bugs, race conditions, or database triggers
- **Validating data immediately after commit** before returning success to user
- **Supporting multiple operation modes** (strict errors or warnings)
- **Working with any Python framework** through extensible integrations

## Installation

```bash
pip install db_guard
```

## Quick Start

### 1. Configure DBGuard

Create `.db_guard` in your project root:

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

### 2. Initialize in Django

```python
# In your Django app or settings
from dbguard import DBGuard, DjangoIntegration

guard = DBGuard(integration=DjangoIntegration())
```

### 3. Add Verification to Your Models

```python
from django.db import models, transaction
from django.apps import AppConfig

class MyAppConfig(AppConfig):
    name = 'myapp'
    
    def ready(self):
        from .models import Account
        from .verification import guard

def create_account(name, email):
    expected_state = {
        'name': name,
        'email': email,
        'is_active': True
    }
    
    account = Account.objects.create(**expected_state)
    
    # Verify after transaction commits
    transaction.on_commit(lambda: guard.verify_state_after_save(
        table_name='account',
        primary_key_column='id',
        primary_key_value=account.id,
        expected_state=expected_state,
    ))
    
    return account
```

## Documentation

- [Project Structure & Architecture](PROJECT_STRUCTURE.md) - Detailed architecture and SOLID principles
- [Django Integration Example](examples/django_example.py) - Complete usage examples
- [API Reference](#api-reference) - All classes and methods

## Features

### ✅ Core Features
- **State Validation** - Compare expected vs actual database state
- **Framework Integration** - Django support built-in, extensible for Flask/FastAPI/etc.
- **Configuration-Driven** - Single `.db_guard` JSON file for all settings
- **Multiple Modes** - STRICT (errors) or WARN (logging)
- **PostgreSQL Support** - Ready for production PostgreSQL databases
- **Type-Safe** - Full type annotations throughout

### 🏗️ Architecture
- **SOLID Principles** - Clean, maintainable, extensible code
- **Dependency Inversion** - Depends on abstractions, not concretions
- **Pluggable Framework Support** - Add new frameworks by implementing 1 interface
- **Database Abstraction** - Add new databases by implementing 1 interface

### 📦 Production Ready
- Configuration validation with clear error messages
- Comprehensive exception hierarchy
- Post-commit verification (no race conditions)
- Logging support

## API Reference

### Main Class: `DBGuard`

```python
from dbguard import DBGuard, DjangoIntegration

guard = DBGuard(
    integration=DjangoIntegration(),
    config_path="examples/db_guard_examples/.db_guard"  # optional
)

# Verify state after save
is_valid = guard.verify_state_after_save(
    table_name="users",
    primary_key_column="id",
    primary_key_value=123,
    expected_state={'name': 'John', 'email': 'john@example.com'},
    database_alias="default"  # Django connection alias
)

# Get configuration
mode = guard.get_mode()  # "STRICT" or "WARN"
app = guard.get_application()  # "Django"
```

### Core Exceptions

```python
from dbguard import (
    DBGuardException,           # Base exception
    StateMismatchError,         # Actual != Expected
    RowNotFoundError,           # Row not found after save
    ConfigurationError,         # .db_guard is invalid
)

try:
    guard.verify_state_after_save(...)
except StateMismatchError as e:
    print(f"Mismatches: {e.differences}")
    print(f"Table: {e.table_name}")
except RowNotFoundError as e:
    print(f"Missing row in: {e.table_name}")
```

### StateValidator (Core Logic)

```python
from dbguard.core import StateValidator

# Manual validation
result = StateValidator.validate(
    expected_state={'name': 'John', 'age': 30},
    actual_state={'name': 'John', 'age': 31},
    mode="STRICT"  # or "WARN"
)
```

### Creating Custom Framework Integration

```python
from dbguard.integrations import FrameworkIntegration

class FlaskIntegration(FrameworkIntegration):
    def get_database_config(self, connection_alias="default"):
        # Return: {"host": "...", "port": 5432, "database": "...", "user": "...", "password": "..."}
        pass
    
    def get_dbguard_mode(self):
        # Return: "STRICT" or "WARN"
        pass
    
    def register_post_save_hook(self, callback):
        # Register callback to run after database commit
        pass
```

### Creating Custom Database Executor

```python
from dbguard.database import DatabaseExecutor

class MySQLExecutor(DatabaseExecutor):
    def fetch_row_by_primary_key(self, table_name, pk_column, pk_value):
        # Return: dict or None
        pass
    
    def close(self):
        # Close database connection
        pass
```

## Configuration Reference

### `.db_guard` File Format

```json
{
  "mode": "STRICT",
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

**All fields are required** - No defaults!

### Mode Options

| Mode | Behavior |
|------|----------|
| `STRICT` | Raises `StateMismatchError` if data doesn't match (default) |
| `WARN` | Logs warning and returns False if data doesn't match |

### Supported Applications

| Application | Status | Package |
|-------------|--------|---------|
| Django | ✅ Full Support | Built-in |
| Flask | 🚧 In Development | Upcoming |
| FastAPI | 🚧 Planned | Upcoming |

### Supported Databases

| Database | Status | Package |
|----------|--------|---------|
| PostgreSQL | ✅ Full Support | Built-in |
| MySQL | 🚧 Planned | Upcoming |
| SQLite | 🚧 Planned | Upcoming |

## Design Philosophy

### Why SOLID?

Clean architecture that scales. Each component is independently testable and replaceable without affecting others.

### Why Strict Configuration?

Eliminates silent failures. All required settings must be explicitly provided - no hidden defaults to surprise you.

### Why Post-Commit Verification?

Ensures verification happens against committed data with transaction isolation. Avoids race conditions and phantom reads.

### Why Framework-Agnostic Core?

Core logic is pure Python with no framework dependencies. Frameworks are added via optional integrations.

## Error Handling

```python
from dbguard import (
    StateMismatchError,
    RowNotFoundError,
    ConfigurationError,
)
from django.http import JsonResponse

def create_user_view(request):
    try:
        user = create_user_with_verification(request.POST)
        return JsonResponse({"success": True, "user_id": user.id})
        
    except StateMismatchError as e:
        # Data was saved but content doesn't match
        return JsonResponse({
            "error": "Data integrity violation",
            "table": e.table_name,
            "mismatches": e.differences,
        }, status=500)
        
    except RowNotFoundError as e:
        # Row wasn't found after save
        return JsonResponse({
            "error": "Identity verification failed",
            "table": e.table_name,
        }, status=500)
        
    except ConfigurationError as e:
        # DBGuard not configured properly
        return JsonResponse({
            "error": "Configuration error",
            "details": str(e),
        }, status=500)
```

## Examples

See [examples/django_example.py](examples/django_example.py) for comprehensive Django integration examples including:

- Basic model save verification
- Model updates with verification
- Using decorators for automatic verification
- Error handling patterns
- Django views integration

## Development

### Current Status: Alpha (0.1.0)

- ✅ Core verification logic
- ✅ Configuration management
- ✅ PostgreSQL database support
- ✅ Django framework integration
- 🚧 Flask integration (in progress)
- 🚧 MySQL support (planned)
- 🚧 Async support (planned)

### Running Tests

```bash
pip install -e ".[dev]"
pytest
```

### Code Quality

```bash
# Type checking
mypy dbguard

# Linting
flake8 dbguard

# Formatting
black dbguard
```

## Contributing

Pull requests welcome! Please:

1. Implement abstract interfaces (FrameworkIntegration or DatabaseExecutor)
2. Follow SOLID principles
3. Add type annotations
4. Include docstrings
5. Write tests
6. Update README

## License

MIT - See LICENSE file

## Support

- 📖 [Documentation](PROJECT_STRUCTURE.md)
- 📝 [Examples](examples/)
- 🐛 [Issue Tracker](https://github.com/username/db-guard/issues)

## Roadmap

- [ ] Flask integration
- [ ] MySQL support
- [ ] AsyncIO support
- [ ] Batch verification API
- [ ] Performance profiling
- [ ] Web dashboard for monitoring
- [ ] SQLAlchemy ORM integration

Local: pip install -e C:\Users\saitw\Documents\GitHub\DBGuard\DBGuard