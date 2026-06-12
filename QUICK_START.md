To adapt your `QUICK_START.md` for both PostgreSQL and SQLite in a Django project, you need to differentiate the configuration approach, as PostgreSQL requires network details while SQLite requires a file path.

Here is the updated documentation snippet:

---

### Updated Configuration & Setup

#### 1. Configure `.db_guard` based on your Database Engine

Create a `.db_guard` file in your project root. Choose the template that matches your Django `settings.py` configuration:

**For PostgreSQL:**
```json
{
  "mode": "STRICT",
  "application": "Django",
  "database": {
    "type": "postgresql",
    "name": "your_db_name",
    "user": "your_db_user",
    "password": "your_db_password",
    "host": "localhost",
    "port": 5432
  }
}
```


**For SQLite:**
```json
{
  "mode": "STRICT",
  "application": "Django",
  "database": {
    "type": "sqlite3",
    "path": "db.sqlite3"
  }
}
```


#### 2. Initialize in Django

In your project's `apps.py` (inside the `ready()` method) or your main `__init__.py`, initialize the guard:

```python
from dbguard import DBGuard, DjangoIntegration

# Initialize once to be used throughout your application
guard = DBGuard(integration=DjangoIntegration())
```


#### 3. Verification Workflow (Works for both)

Because `DBGuard` uses the `DjangoIntegration` layer to fetch the correct configuration, your verification code remains **database-agnostic**. The code you write to verify a record will work regardless of whether your underlying database is SQLite or PostgreSQL:

```python
from django.db import transaction

def save_and_verify(instance, expected_state):
    # Save the instance
    instance.save()

    # The same verification code works for both SQLite and Postgres
    transaction.on_commit(lambda: guard.verify_state_after_save(
        table_name=instance._meta.db_table,
        primary_key_column='id',
        primary_key_value=instance.id,
        expected_state=expected_state,
    ))
```


### Key Differences to Remember:
*   **PostgreSQL**: DBGuard communicates via TCP/IP. Ensure `host` and `port` in `.db_guard` match your `settings.py`.
*   **SQLite**: DBGuard communicates directly with the database file. Ensure the `path` in `.db_guard` points to the exact location of your `db.sqlite3` file relative to the project root.
*   **Integration Layer**: The `DjangoIntegration` class automatically handles the bridge between Django's internal database settings and DBGuard's requirement for a connection config. Ensure your Django `DATABASES` setting correctly maps to the configuration you provide in `.db_guard`.