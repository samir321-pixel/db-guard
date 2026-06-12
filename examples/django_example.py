"""
Example: Using DBGuard with Django

This example shows how to integrate DBGuard with a Django application.
"""

from django.db import models, transaction
from dbguard import DBGuard, DjangoIntegration

# Initialize DBGuard once (typically in your Django app's apps.py or __init__.py)
guard: DBGuard = DBGuard(
    integration=DjangoIntegration(),
    config_path="db_guard_examples/.db_guard"
)


class User(models.Model):
    """Example Django model."""

    username = models.CharField(max_length=100, unique=True)
    email = models.EmailField(unique=True)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "users_user"


def create_user_with_verification(username: str, email: str, first_name: str, last_name: str) -> User:
    """
    Create a user with post-save verification.

    This example demonstrates the full DBGuard workflow:
    1. Define expected state
    2. Create the object
    3. Register post-save verification
    4. DBGuard verifies after transaction commit
    """
    # Step 1: Define expected state (developer's responsibility)
    expected_state = {
        "username": username,
        "email": email,
        "first_name": first_name,
        "last_name": last_name,
        "is_active": True,  # We default this to True
    }

    # Step 2: Create the object
    user = User.objects.create(**expected_state)

    # Step 3: Register post-save verification
    # This callback runs AFTER the transaction commits
    def verify_user():
        guard.verify_state_after_save(
            table_name="users_user",
            primary_key_column="id",
            primary_key_value=user.id,
            expected_state=expected_state,
            database_alias="default",  # Django database alias
        )

    transaction.on_commit(verify_user)

    return user


def update_user_with_verification(user_id: int, updates: dict) -> User:
    """
    Update a user with post-save verification.

    Example: update_user_with_verification(1, {"first_name": "Jane"})
    """
    user = User.objects.get(id=user_id)

    # Prepare expected state
    expected_state = {
        "username": user.username,
        "email": user.email,
        "first_name": updates.get("first_name", user.first_name),
        "last_name": updates.get("last_name", user.last_name),
        "is_active": updates.get("is_active", user.is_active),
    }

    # Update the user
    for field, value in updates.items():
        setattr(user, field, value)
    user.save()

    # Register verification
    def verify_user():
        guard.verify_state_after_save(
            table_name="users_user",
            primary_key_column="id",
            primary_key_value=user.id,
            expected_state=expected_state,
        )

    transaction.on_commit(verify_user)

    return user


# Alternative approach: Using a Decorator
from functools import wraps
from typing import Callable, Any


def with_dbguard_verification(
    table_name: str,
    pk_column: str,
    pk_field_name: str,
    expected_fields: list[str],
) -> Callable:
    """
    Decorator to automatically add DBGuard verification to model save methods.

    Usage:
        @with_dbguard_verification(
            table_name="users_user",
            pk_column="id",
            pk_field_name="id",
            expected_fields=["username", "email", "first_name"]
        )
        def create_user(username, email, first_name):
            ...
    """

    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            # Call the original function
            result = func(*args, **kwargs)

            # Extract the object (assuming it's the return value)
            if isinstance(result, models.Model):
                obj = result
                pk_value = getattr(obj, pk_field_name)

                # Build expected state from the object
                expected_state = {
                    field: getattr(obj, field) for field in expected_fields
                }

                # Register verification
                def verify_after_commit():
                    guard.verify_state_after_save(
                        table_name=table_name,
                        primary_key_column=pk_column,
                        primary_key_value=pk_value,
                        expected_state=expected_state,
                    )

                transaction.on_commit(verify_after_commit)

            return result

        return wrapper

    return decorator


# Usage of decorator:
# @with_dbguard_verification(
#     table_name="users_user",
#     pk_column="id",
#     pk_field_name="id",
#     expected_fields=["username", "email", "is_active"]
# )
# def create_user(username, email):
#     return User.objects.create(username=username, email=email, is_active=True)


# Django views example
from django.http import JsonResponse
from django.shortcuts import get_object_or_404


def create_user_view(request):
    """Django view that creates a user with verification."""
    try:
        user = create_user_with_verification(
            username=request.POST["username"],
            email=request.POST["email"],
            first_name=request.POST["first_name"],
            last_name=request.POST["last_name"],
        )
        return JsonResponse({"status": "success", "user_id": user.id})

    except Exception as e:
        return JsonResponse({"status": "error", "message": str(e)}, status=400)


def update_user_view(request, user_id: int):
    """Django view that updates a user with verification."""
    try:
        user = update_user_with_verification(
            user_id=user_id,
            updates={
                "first_name": request.POST.get("first_name"),
                "last_name": request.POST.get("last_name"),
            },
        )
        return JsonResponse({"status": "success", "user_id": user.id})

    except Exception as e:
        return JsonResponse({"status": "error", "message": str(e)}, status=400)


# Error handling example
from dbguard import StateMismatchError, RowNotFoundError


def create_user_with_error_handling(username: str, email: str):
    """Example showing proper error handling."""
    try:
        user = create_user_with_verification(username, email, "John", "Doe")

        # This verification happens after transaction.on_commit()
        # which is triggered at the end of the request

        return user

    except StateMismatchError as e:
        # Data was saved but doesn't match expected state
        print(f"❌ Data integrity violation!")
        print(f"   Table: {e.table_name}")
        print(f"   Primary Key: {e.primary_key_value}")
        print(f"   Mismatches: {e.differences}")
        raise

    except RowNotFoundError as e:
        # Row wasn't found after save (shouldn't normally happen)
        print(f"❌ Row not found after save!")
        print(f"   Table: {e.table_name}")
        print(f"   Primary Key: {e.primary_key_value}")
        raise


# Configuration in Django settings.py
"""
# .db_guard file (in project root)
{
  "mode": "STRICT",
  "application": "Django",
  "database": {
    "name": "my_app_db",
    "user": "db_user",
    "password": "secure_password",
    "host": "localhost",
    "port": 5432
  }
}

# settings.py
DBGUARD_MODE = "STRICT"  # or "WARN"

# If you want to check state_verifier status
from dbguard import DBGuard, DjangoIntegration
state_verifier = DBGuard(DjangoIntegration())
print(f"Mode: {state_verifier.get_mode()}")
print(f"Application: {state_verifier.get_application()}")
"""

