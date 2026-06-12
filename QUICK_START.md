# DBGuard Quick Start Guide

## 5-Minute Setup

### Step 1: Install

```bash
pip install db_guard
```

### Step 2: Configure

Create `.db_guard` in your project root:

```json
{
  "mode": "STRICT",
  "application": "Django",
  "database": {
    "name": "your_db",
    "user": "your_user",
    "password": "your_password",
    "host": "localhost",
    "port": 5432
  }
}
```

### Step 3: Initialize (Django)

In your `settings.py` or `apps.py`:

```python
from dbguard import DBGuard, DjangoIntegration

# Initialize once
guard = DBGuard(integration=DjangoIntegration())
```

### Step 4: Use in Models

```python
from django.db import models, transaction

class User(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()

# When creating a user:
from myapp.guard import guard

def create_user(name, email):
    expected_state = {
        'name': name,
        'email': email,
    }
    
    user = User.objects.create(**expected_state)
    
    # Register verification
    transaction.on_commit(lambda: guard.verify_state_after_save(
        table_name='user',
        primary_key_column='id',
        primary_key_value=user.id,
        expected_state=expected_state,
    ))
    
    return user
```

## What Happens

1. **Before Save**: You define expected data
   ```python
   expected_state = {'name': 'John', 'email': 'john@example.com'}
   ```

2. **During Save**: Normal ORM operation
   ```python
   user = User.objects.create(**expected_state)
   ```

3. **After Commit**: DBGuard verifies
   ```
   - Queries database directly (bypassing ORM cache)
   - Compares actual row with expected_state
   - Either raises error or logs warning based on mode
   ```

## Common Patterns

### Pattern 1: Simple Create

```python
user = User.objects.create(name='Alice', email='alice@example.com')

transaction.on_commit(lambda: guard.verify_state_after_save(
    table_name='users_user',
    primary_key_column='id',
    primary_key_value=user.id,
    expected_state={'name': 'Alice', 'email': 'alice@example.com'},
))
```

### Pattern 2: Update with Verification

```python
user = User.objects.get(id=1)
new_name = 'Bob'

user.name = new_name
user.save()

expected_state = {
    'name': new_name,
    'email': user.email,  # unchanged
}

transaction.on_commit(lambda: guard.verify_state_after_save(
    table_name='users_user',
    primary_key_column='id',
    primary_key_value=user.id,
    expected_state=expected_state,
))
```

### Pattern 3: Helper Function

```python
def verified_create(model_class, **kwargs):
    """Create and verify."""
    instance = model_class.objects.create(**kwargs)
    
    transaction.on_commit(lambda: guard.verify_state_after_save(
        table_name=model_class._meta.db_table,
        primary_key_column='id',
        primary_key_value=instance.id,
        expected_state=kwargs,
    ))
    
    return instance

# Usage
user = verified_create(User, name='Charlie', email='charlie@example.com')
```

### Pattern 4: Decorator

```python
from functools import wraps

def with_verification(*expected_fields):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            result = func(*args, **kwargs)
            
            if hasattr(result, 'id'):
                expected = {f: getattr(result, f) for f in expected_fields}
                transaction.on_commit(lambda: guard.verify_state_after_save(
                    table_name=result._meta.db_table,
                    primary_key_column='id',
                    primary_key_value=result.id,
                    expected_state=expected,
                ))
            
            return result
        return wrapper
    return decorator

# Usage
@with_verification('name', 'email', 'is_active')
def create_user(name, email):
    return User.objects.create(name=name, email=email, is_active=True)
```

## Error Handling

### STRICT Mode (raises errors)

```python
from dbguard import StateMismatchError, RowNotFoundError

try:
    guard.verify_state_after_save(...)
except StateMismatchError as e:
    print(f"❌ Data mismatch in {e.table_name}")
    print(f"   Primary Key: {e.primary_key_value}")
    print(f"   Differences: {e.differences}")
except RowNotFoundError as e:
    print(f"❌ Row not found in {e.table_name}")
```

### WARN Mode (logs warnings)

```json
{
  "mode": "WARN",
  ...
}
```

Mismatches are logged but don't raise exceptions.

## Configuration Options

### Mode

```json
{
  "mode": "STRICT"  // or "WARN"
}
```

| Mode | Behavior |
|------|----------|
| STRICT | Raise error if mismatch (recommended default) |
| WARN | Log warning if mismatch, return False |

### Database Options

```json
{
  "database": {
    "host": "localhost",      // Machine running PostgreSQL
    "port": 5432,             // PostgreSQL port
    "name": "my_database",    // Database name
    "user": "db_user",        // PostgreSQL user
    "password": "secret"      // PostgreSQL password
  }
}
```

## Verifying It Works

```python
from dbguard import DBGuard, DjangoIntegration

guard = DBGuard(integration=DjangoIntegration())

# Should print configuration
print(f"Mode: {guard.get_mode()}")          # STRICT
print(f"Application: {guard.get_application()}")  # Django
```

## Common Issues

### Issue: `ConfigurationError: Configuration file '.db_guard' not found`

**Solution**: Create `.db_guard` file in project root

```json
{
  "mode": "STRICT",
  "application": "Django",
  "database": {
    "name": "db_name",
    "user": "db_user",
    "password": "password",
    "host": "localhost",
    "port": 5432
  }
}
```

### Issue: `RowNotFoundError: Row not found in users_user`

**Possible Causes**:
1. Table name is wrong (use `Model._meta.db_table`)
2. Primary key value doesn't exist
3. Row was deleted between save and commit

### Issue: `StateMismatchError: State Mismatch Detected`

**Possible Causes**:
1. Database trigger modified the data
2. ORM calculated field was saved differently
3. Data type coercion (e.g., int vs string)

**Solution**: Check the `differences` in exception:
```python
except StateMismatchError as e:
    for field, diff in e.differences.items():
        print(f"{field}: expected={diff['expected']}, actual={diff['actual']}")
```

## Next Steps

1. ✅ Create `.db_guard` configuration
2. ✅ Initialize `DBGuard` with framework integration
3. ✅ Add `verify_state_after_save()` to your save operations
4. ✅ Handle exceptions appropriately
5. Read [Full Documentation](PROJECT_STRUCTURE.md)
6. See [Django Examples](examples/django_example.py)

## Need Help?

- 📖 Check [Project Structure & Architecture](PROJECT_STRUCTURE.md)
- 📝 See [Django Examples](examples/django_example.py)
- 🐛 Report issues on GitHub

