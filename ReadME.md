This project, named **DBGuard**, is a Python library designed to ensure data integrity and consistency within databases. It acts as a guard for your database, verifying that the data conforms to expected states and alerting you to any discrepancies.

Here's a comprehensive guide to DBGuard:

### 1. What is DBGuard?

DBGuard is a Python package that provides a robust mechanism for validating the state of data in your databases. It allows you to define an expected state for specific rows in your database tables and then verifies if the actual data matches this expectation.

### 2. Why is it Required?

In complex applications, especially those with multiple developers or long lifecycles, maintaining data integrity can be challenging. Unexpected data modifications, bugs in data processing logic, or even manual errors can lead to an inconsistent database state. DBGuard is required to proactively identify and report these inconsistencies, preventing potential data corruption and application malfunctions.

### 3. What Problem is this Package Solving?

DBGuard solves the problem of **unnoticed data drift and inconsistencies in databases**. It addresses the challenge of ensuring that the data within your database remains in a predictable and expected state, especially in dynamic environments where data is frequently updated. By implementing state validation, it helps catch issues early in the development or operational cycle, rather than discovering them through application errors or data corruption.

### 4. How it is Need to Configure?

Configuration is done through a file, typically named `.db_guard` or `sqlite_db_guard`, located at the root of your project or specified during initialization. This file is in JSON format and contains the following key elements:

*   `mode`: Defines the strictness of the validation. It can be set to `"STRICT"` (raises errors on discrepancies) or `"LAX"` (logs warnings).
*   `application`: The name of your application (e.g., "Django").
*   `database`: A nested object containing database connection details.
    *   For PostgreSQL: `name`, `user`, `password`, `host`, `port`.
    *   For SQLite: `type` (set to `"sqlite3"`) and `path` to the database file.

**Example `.db_guard` (PostgreSQL):**
```json
{
  "mode": "STRICT",
  "application": "Django",
  "database": {
    "name": "your_db_name",
    "user": "your_db_user",
    "password": "your_db_password",
    "host": "localhost",
    "port": 5432
  }
}
```


**Example `sqlite_db_guard` (SQLite):**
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


### 5. How to Install?

DBGuard can be installed using pip. It is listed as a dependency in the `pyproject.toml` and `requirements.txt` files.

```shell script
pip install -r requirements.txt
```

or
```shell script
pip install dbguard
```

(Assuming `dbguard` is published to a package index)

### 6. How it Works?

1.  **Initialization:** You create an instance of `StateVerifier`, optionally providing the path to your configuration file.
2.  **Configuration Loading:** The `ConfigLoader` reads and validates your configuration file, determining the database connection details and the validation mode (`STRICT` or `LAX`).
3.  **Database Connection:** Based on the configuration, `DatabaseProvider` selects the appropriate adapter (e.g., `PostgresqlAdapter`, `SQLiteAdapter`) to establish a connection to your database and obtains an executor.
4.  **Row Fetching:** The `verify` method uses the executor to fetch a specific row from a given table using its primary key.
5.  **State Validation:**
    *   If the row is found, the `StateValidator` compares the `expected_state` (provided by you) with the `actual_state` fetched from the database.
    *   If the row is not found and the mode is `STRICT`, a `RowNotFoundError` is raised.
    *   If discrepancies are found and the mode is `STRICT`, a `StateMismatchError` is raised, detailing the differences.
    *   If the mode is `LAX`, any discrepancies or missing rows will result in a warning log.
6.  **Resource Cleanup:** The database connection is always closed, even if errors occur.

### 7. How it Can Be Extended?

*   **Database Support:** New database types can be supported by creating a new adapter class (e.g., `MySqlAdapter`) that inherits from `BaseAdapters` and implements the `get_adapter` method. This new adapter would then need to be registered with the `DatabaseProvider`.
*   **Configuration Loading Strategies:** Custom configuration loading strategies could be implemented for different configuration formats or sources.
*   **Validation Logic:** The `StateValidator` can be extended to include more sophisticated validation rules beyond simple field-by-field comparison.

### 8. What Code Patterns Principle it is Following?

*   **Strategy Pattern:** Used for database connection (`BaseAdapters`, `PostgresqlAdapter`, `SQLiteAdapter`) and configuration loading (`BaseConfigLoader`, `PostgresConfigLoader`, `SQLiteConfigLoader`). This allows for interchangeable algorithms and database support.
*   **Dependency Injection:** The `ConfigLoader` and `DatabaseProvider` are responsible for creating and providing necessary dependencies (like adapters and configurations).
*   **Template Method Pattern:** Implicitly used in the `BaseDatabaseExecutorStrategy` and `BaseConfigLoader` where abstract methods define the skeleton of an operation, and concrete subclasses provide the specific implementation.
*   **Enum:** `DatabaseType` enum is used for type-safe representation of database types.
*   **Error Handling:** Custom exceptions (`BaseGuardException`, `ConfigurationError`, `RowNotFoundError`, `StateMismatchError`, `ExecutorError`) are used to provide clear and specific error information.

### 9. Current Implementation Process

The current implementation process is detailed in the `process_flow.md` file. It outlines the sequence of operations from configuration loading and database connection to row fetching and state validation, including error handling and resource cleanup.

### 10. How it Will Reduce Developer Testing Phases?

DBGuard can significantly reduce developer testing by:

*   **Automated Data Integrity Checks:** It integrates seamlessly into CI/CD pipelines or pre-commit hooks, automatically verifying data states. This catches data-related issues early, reducing the need for extensive manual testing focused on data consistency.
*   **Early Error Detection:** By validating data against expected states, it helps developers identify bugs in data manipulation logic much sooner, preventing these bugs from propagating into later testing phases or production.
*   **Reduced Debugging Time:** When an error occurs, DBGuard provides detailed information about the state mismatch or missing row, significantly speeding up the debugging process.
*   **Documentation of Expected State:** The `expected_state` provided to the `verify` method serves as a form of executable documentation for the data structure, making it easier for developers to understand and work with the data.

### 12. Which Database It is Currently Supporting?

DBGuard currently supports:

*   **PostgreSQL**
*   **SQLite3**

### 13. How Much Important is This?

The importance of DBGuard is **high** for any application where data integrity is critical. This includes:

*   **Financial applications:** Accuracy of financial data is paramount.
*   **E-commerce platforms:** Consistency in product, order, and user data is vital for smooth operation.
*   **Data-intensive applications:** Where data is frequently updated and consistency is hard to maintain manually.
*   **Applications with complex data relationships:** To ensure that changes in one part of the database do not inadvertently corrupt related data.

It provides a safety net against data corruption and ensures the reliability of your application's data layer.

### 14. Share the Directory Structure

```
DBGuard/
  - dbguard/
    - common/
      - enums/
        - __init__.py
        - database_type.py
      - __init__.py
    - config_loader/
      - error_codes/
        - __init__.py
        - config_load_error_code.py
      - strategies/
        - __init__.py
        - base_config_loader.py
        - postgres_config_loader.py
        - sqlite_config_loader.py
      - __init__.py
      - config_loader.py
      - config_validator.py
    - core/
      - exceptions/
        - __init__.py
        - base_guard_exception.py
        - configuration_error.py
        - row_not_found_error.py
        - state_mismatch_error.py
      - __init__.py
      - state_validator.py
    - databases/
      - adapters/
        - __init__.py
        - base_adapters.py
        - postgresql_adapter.py
        - sqlite_adapter.py
      - error_codes/
        - __init__.py
        - executor_error.py
      - executors/
        - __init__.py
        - base_database_executor.py
        - postgres.py
        - sqlite.py
      - __init__.py
      - database_providers.py
    - process_flow/
      - process_flow.md
    - state_verifier/
      - __init__.py
      - state_verifier.py
    - tests/
      - __init__.py
      - conftest.py
    - __init__.py
  - examples/
    - db_guard_examples/
      - .db_guard
      - sqlite_db_guard
  - .flake8
  - .gitattributes
  - .pre-commit-config.yaml
  - LICENSE
  - poetry.lock
  - pyproject.toml
  - requirements.txt
```


### 15. How to Integrate and Use DBGuard in Different Python Applications?

Integrating DBGuard into your Python application is straightforward.

**1. Installation:**
First, ensure DBGuard is installed in your project's environment:
```shell script
pip install dbguard
```

or install from requirements:
```shell script
pip install -r requirements.txt
```


**2. Configuration:**
Create a configuration file (e.g., `.db_guard`) in your project's root directory. Tailor it to your database (PostgreSQL or SQLite) and desired `mode` (STRICT or LAX).

**3. Usage in Your Application:**

You will primarily interact with the `StateVerifier` class. Here's how you can use it within your application logic:

```python
from dbguard.state_verifier import StateVerifier
from dbguard.core.exceptions import RowNotFoundError, StateMismatchError, ConfigurationError

# --- Example Integration ---

# Assume you have a function that processes user data and updates a 'users' table.
# You want to ensure that after the update, the user's record is in the expected state.

def update_user_profile(user_id: int, new_email: str):
    """Updates a user's email and verifies the state afterwards."""

    try:
        # 1. Initialize StateVerifier (pass path to config if not in root or named differently)
        # For example, if your config is in a 'config/' directory:
        # verifier = StateVerifier(config_path="config/.db_guard")
        verifier = StateVerifier() # Assumes .db_guard is in the project root

        # 2. Define the expected state of the user record AFTER the update
        #    (You'll likely fetch this expected state from a reliable source or
        #     have it defined elsewhere in your application logic)
        expected_user_state = {
            "user_id": user_id,
            "email": new_email,
            "is_active": True, # Assuming other fields should also match
            # ... other fields
        }

        # 3. Perform your database update operation (using your existing ORM or DB library)
        #    For demonstration, let's assume this is your update logic:
        print(f"Updating user {user_id} with email {new_email}...")
        # Replace with your actual database update code
        # Example: db_session.query(User).filter_by(user_id=user_id).update({"email": new_email})
        #          db_session.commit()

        print("Database update performed.")

        # 4. Verify the state of the updated row
        #    'table_name': 'users'
        #    'primary_key_column': 'user_id'
        #    'primary_key_value': user_id
        is_state_valid = verifier.verify(
            table_name="users",
            primary_key_column="user_id",
            primary_key_value=user_id,
            expected_state=expected_user_state
        )

        if is_state_valid:
            print(f"✅ User {user_id} state verified successfully!")
            return True
        else:
            # This branch is typically reached only if mode is 'LAX' and a warning was logged.
            print(f"⚠️ User {user_id} state verification completed with warnings (check logs).")
            return False

    except RowNotFoundError as e:
        print(f"❌ Error: Row not found for user {user_id}. Details: {e}")
        # Handle the case where the user record was deleted or never existed
        return False
    except StateMismatchError as e:
        print(f"❌ Error: State mismatch for user {user_id}. Details: {e}")
        # Handle the critical state inconsistency as per your application's error handling policy
        # This is where DBGuard's STRICT mode is most valuable
        return False
    except ConfigurationError as e:
        print(f"❌ Configuration Error: Could not initialize DBGuard. Details: {e}")
        # Handle configuration issues (e.g., missing file, invalid JSON, incorrect DB credentials)
        return False
    except Exception as e:
        print(f"❌ An unexpected error occurred: {e}")
        # Handle any other unexpected exceptions during verification
        return False

# --- How to call the function ---
if __name__ == "__main__":
    # Example 1: Successful update and verification (assuming expected state matches actual)
    print("\n--- Test Case 1: Successful Verification ---")
    update_user_profile(user_id=1, new_email="updated.user@example.com")

    # Example 2: Simulating a state mismatch (if your update logic didn't set is_active to True)
    # To test this, you'd need to adjust the 'expected_user_state' within the function
    # or simulate a DB state that doesn't match what's expected.
    # For this example, let's imagine a scenario where 'is_active' was incorrectly set to False
    # and our expected state still has it as True. If 'STRICT' mode is on, StateMismatchError will be raised.
    # print("\n--- Test Case 2: State Mismatch (STRICT mode) ---")
    # update_user_profile(user_id=2, new_email="mismatch@example.com")

    # Example 3: Simulating a Row Not Found error (if user_id=3 doesn't exist)
    # print("\n--- Test Case 3: Row Not Found ---")
    # update_user_profile(user_id=3, new_email="nonexistent@example.com")
```


**Explanation of Integration and Behavior:**

*   **Python Application Integration:**
    *   You import the `StateVerifier` class from `dbguard.state_verifier`.
    *   You instantiate `StateVerifier`, optionally providing the path to your configuration file. If not provided, it defaults to `.db_guard` in the current working directory.
    *   You call the `verifier.verify()` method, passing:
        *   `table_name`: The name of the database table.
        *   `primary_key_column`: The name of the primary key column.
        *   `primary_key_value`: The value of the primary key for the row you want to verify.
        *   `expected_state`: A dictionary representing the exact state you expect the row to be in. This is crucial and must accurately reflect your desired data state.

*   **Behavior and Responses:**

    *   **Success Case:**
        *   If the `verify` method successfully fetches the row and its actual state matches the `expected_state` (according to the defined `mode`), the method returns `True`.
        *   In the `STRICT` mode, no exceptions are raised, and execution continues normally.
        *   In the `LAX` mode, it also returns `True`, but any minor discrepancies that don't warrant an error would have been logged as warnings.

    *   **Failure Cases:**

        *   **`RowNotFoundError`:**
            *   **Trigger:** If the specified `primary_key_value` does not exist in the `table_name`.
            *   **Behavior:**
                *   In `STRICT` mode: An exception of type `RowNotFoundError` is raised. Your application should catch this exception and handle it appropriately (e.g., log the error, notify an administrator, or perform a fallback action).
                *   In `LAX` mode: The exception is caught internally, a warning is logged (e.g., "Row not found in table 'X' with PK 'Y'"), and the `verify` method returns `False`.

        *   **`StateMismatchError`:**
            *   **Trigger:** If the row exists, but one or more of its fields do not match the values in the `expected_state` dictionary.
            *   **Behavior:**
                *   In `STRICT` mode: An exception of type `StateMismatchError` is raised. This exception will contain details about the differences between the expected and actual states, including the table name, primary key value, and the specific fields that mismatched. Your application must catch this to handle critical data integrity failures.
                *   In `LAX` mode: The exception is caught internally, a warning is logged detailing the mismatches, and the `verify` method returns `False`.

        *   **`ConfigurationError`:**
            *   **Trigger:** If the configuration file is missing, malformed (invalid JSON), or contains incorrect database connection details, or if an unsupported database type is specified.
            *   **Behavior:** An exception of type `ConfigurationError` is raised during the `StateVerifier` initialization or when `verify` is called. This prevents the tool from running with invalid settings. Your application should catch this to inform the user or developer about the configuration problem.

        *   **Database Connection Errors (raised as `ExecutorError` or similar):**
            *   **Trigger:** If DBGuard cannot connect to the database (e.g., wrong credentials, database server down, network issues).
            *   **Behavior:** These errors are typically caught by DBGuard's internal mechanisms and re-raised as `ConfigurationError` or specific DB connection errors if they occur during the adapter's `get_adapter` call. The `finally` block ensures the connection is attempted to be closed, even if errors occurred.

        *   **Other Unexpected Errors:**
            *   Any other unforeseen exceptions during the process will be caught and can be handled by a general `except Exception as e:` block in your integration code.

By integrating DBGuard and handling its potential exceptions, you can build more resilient applications that actively safeguard their data integrity.
