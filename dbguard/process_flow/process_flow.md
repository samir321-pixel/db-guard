# DBGuard Project Process Flow

This document outlines the general execution flow of the DBGuard project.

## 1. Initialization and Configuration Loading

-   The process begins when an instance of `StateVerifier` is created, optionally taking a `config_path` (defaults to ".db_guard").
-   Inside `StateVerifier.__init__`:
    -   A `ConfigLoader` is instantiated with the provided `config_path`.
    -   `ConfigLoader._load_config()` reads the configuration file (e.g., `.db_guard` or `sqlite_db_guard`) and parses it as JSON.
        -   **Error Handling:** `FileNotFoundError` or `json.JSONDecodeError` will raise `ConfigLoadErrorCode`.
    -   `ConfigLoader.validate()` is called, which in turn calls `ConfigValidator.validate()`.
        -   `ConfigValidator.validate()` checks for the presence of essential keys: `application`, `db_type`, `database`, and `mode`. Missing keys raise `ConfigLoadErrorCode`.
    -   `ConfigLoader._get_db_strategy()` determines the database type (e.g., "postgres", "sqlite") from the config.
        -   It instantiates the appropriate strategy (e.g., `PostgresConfigLoader`, `SQLiteConfigLoader`).
        -   **Error Handling:** Unsupported `db_type` raises `ConfigLoadErrorCode`.
    -   The `db_config` and `mode` are stored in the `StateVerifier` instance.

## 2. Database Connection and Executor Acquisition

-   When the `StateVerifier.verify()` method is called:
    -   `DatabaseProvider.get_executor(self.db_config)` is invoked.
    -   `DatabaseProvider` looks up the registered adapter based on the `db_type` from `db_config`.
        -   **Registration:** `SQLiteAdapter` and `PostgresqlAdapter` are registered with `DatabaseType.SQLITE3` and `DatabaseType.POSTGRESQL` respectively.
    -   The appropriate adapter (e.g., `SQLiteAdapter` or `PostgresqlAdapter`)'s `get_adapter()` method is called with the `db_config`.
        -   This method establishes the actual database connection (e.g., using `psycopg2.connect` or `sqlite3.connect`).
        -   **Error Handling:** Connection errors raise `ExecutorError` or `ConnectionError`.
    -   An executor instance (e.g., `SQLite3Executor` or `PostgreSQLExecutor`) is returned, holding the active database connection.

## 3. Row Fetching

-   The `StateVerifier.verify()` method then calls the executor's `fetch_row_by_primary_key()` method, passing the `table_name`, `primary_key_column`, and `primary_key_value`.
    -   The executor constructs and executes a SQL query to retrieve the specific row.
    -   **Error Handling:** Database query errors raise `ExecutorError`.
-   The fetched row is returned as a dictionary or `None` if not found.

## 4. State Validation

-   If a row is found (`actual_row` is not `None`):
    -   `StateValidator.validate()` is called with the `expected_state`, `actual_row`, `table_name`, `primary_key_value`, and `mode`.
    -   `StateValidator._find_differences()` compares the `expected_state` and `actual_state` dictionaries field by field.
    -   If differences are found:
        -   `StateValidator._format_error_message()` creates a detailed error message.
        -   If `mode` is "STRICT", a `StateMismatchError` is raised.
        -   If `mode` is "LAX", a warning is logged, and `False` is returned.
    -   If no differences are found, `True` is returned.
-   If the row is not found (`actual_row` is `None`):
    -   If `mode` is "STRICT", a `RowNotFoundError` is raised.
    -   If `mode` is "LAX", `False` is returned.

## 5. Resource Cleanup

-   A `finally` block in `StateVerifier.verify()` ensures that `executor.close()` is called, releasing the database connection.

## Diagrammatic Representation (Conceptual)
graph TD
    %% Main Components
    subgraph Core Logic
        SV(StateVerifier)
        CL(ConfigLoader)
        CV(ConfigValidator)
        SV_ERR{State Mismatch Error}
        RNErr(Row Not Found Error)
        ConfErr(Configuration Error)
        SDV(StateValidator)
    end

    subgraph Configuration Handling
        DBT(DatabaseType Enum)
        C_REGISTRY["ConfigLoader Strategy Registry"]
        CL_STRATEGY{DB Config Strategy}
        C_LOADER_REGISTRY["PostgresConfigLoader, SQLiteConfigLoader, ..."]
    end

    subgraph Database Integration
        DP(DatabaseProvider)
        DBA_REGISTRY["DatabaseProvider Registry"]
        DBA_STRATEGY{DB Adapter Strategy}
        ADAPTERS["PostgresqlAdapter, SQLiteAdapter, ..."]
        DB_CONN(Database Connection)
        DB_EXEC(Database Executor)
    end

    subgraph Database
        DB[(Actual Database)]
    end

    %% Flow
    User --> SV(Initialize StateVerifier)
    SV --> CL(Initialize ConfigLoader)
    CL --> CL_LOAD_CONFIG(Load Config File)
    CL_LOAD_CONFIG -->|JSON Config Data| CL
    CL --> CV(Validate Config Structure)
    CV -->|Checks for application, db_type, database, mode| CL

    CL --> DBT_ENUM(Parse db_type string to DatabaseType Enum)
    DBT_ENUM --> DBT

    DBT --> C_REGISTRY
    C_REGISTRY --> CL_STRATEGY{Get Strategy Class from Registry}
    CL_STRATEGY --> C_LOADER_REGISTRY
    C_LOADER_REGISTRY -->|Instantiate Strategy Class| CL_STRATEGY

    CL_STRATEGY -->|Strategy Instance| CL(Store Strategy)
    CL --> |Config Data| CONF_VALIDATE(Validate DB-specific Config)
    CONF_VALIDATE --> CL_STRATEGY

    %% Error paths for Config
    CL_LOAD_CONFIG -->|File Not Found/Invalid JSON| ConfErr(ConfigLoadErrorCode)
    CV -->|Missing Key| ConfErr
    DBT_ENUM -->|Invalid db_type String| ConfErr
    CL_STRATEGY -->|Strategy Not Registered| ConfErr

    %% Verification Flow
    SV --> VERIFY(Call verify method)
    VERIFY --> DP(Get DB Executor)

    DP --> DBA_REGISTRY
    DBT_ENUM --> DBA_REGISTRY %% DatabaseType used here too
    DBA_REGISTRY --> DBA_STRATEGY{Get Adapter from Registry}
    DBA_STRATEGY --> ADAPTERS
    ADAPTERS -->|Instantiate Adapter| DBA_STRATEGY

    DBA_STRATEGY --> DB_CONN(Establish Database Connection)
    DB_CONN --> DB_EXEC(Get Database Executor)
    DB_EXEC --> VERIFY

    VERIFY --> DB_EXEC_FETCH(Fetch Row by PK)
    DB_EXEC_FETCH --> DB[(Actual Database)]
    DB -->|Row Data or None| DB_EXEC_FETCH

    DB_EXEC_FETCH --> |Row Found| SDV(Validate State)
    DB_EXEC_FETCH --> |Row Not Found| HANDLE_NOT_FOUND{Handle Row Not Found}

    HANDLE_NOT_FOUND -->|Mode is STRICT| RNErr(Raise RowNotFoundError)
    HANDLE_NOT_FOUND -->|Mode is LAX| LOG_WARN(Log Warning)

    SDV -->|Compare Expected vs Actual| SDV_DIFF{Differences Found?}
    SDV_DIFF -->|No| VERIFY_SUCCESS(Return True)
    SDV_DIFF -->|Yes| SV_ERR{Raise StateMismatchError (STRICT)}
    SDV_DIFF -->|Yes| LOG_WARN_DIFF(Log Warning, Return False - LAX)

    %% Cleanup
    VERIFY -->|Finally block| DB_EXEC_CLOSE(Close DB Connection)
    DB_EXEC_CLOSE -->|Connection Closed| END(End Process)

    %% Connections to errors
    SV_ERR --> END
    RNErr --> END
    ConfErr --> END
    LOG_WARN --> END
    LOG_WARN_DIFF --> END
    VERIFY_SUCCESS --> END

    %% Style (Optional - for Mermaid Live Editor)
    classDef component fill:#f9f,stroke:#333,stroke-width:2px;
    classDef enum fill:#ccf,stroke:#333,stroke-width:2px;
    classDef registry fill:#cfc,stroke:#333,stroke-width:2px;
    classDef error fill:#f99,stroke:#333,stroke-width:2px;
    classDef process fill:#fff,stroke:#333,stroke-width:1px;

    class SV,CL,CV,SDV,DP,DB_CONN,DB_EXEC component;
    class DBT enum;
    class C_REGISTRY,DBA_REGISTRY registry;
    class SV_ERR,RNErr,ConfErr error;
    class CL_LOAD_CONFIG,CONF_VALIDATE,DBT_ENUM,CL_STRATEGY,ADAPTERS,DB_EXEC_FETCH,HANDLE_NOT_FOUND,SDV_DIFF,LOG_WARN,LOG_WARN_DIFF,VERIFY_SUCCESS,DB_EXEC_CLOSE process;
    class DB process;
