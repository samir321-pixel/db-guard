"""
DBGuard - Database Integrity Verification System

A pluggable database state verification system that validates actual database
state matches expected state after save operations.

Supports Django and extensible to other Python frameworks.
"""

from dbguard.guard import DBGuard
from dbguard.core import (
    DBGuardException,
    StateMismatchError,
    RowNotFoundError,
    ConfigurationError,
)
from dbguard.integrations import FrameworkIntegration
from dbguard.integrations.django import DjangoIntegration
from dbguard.integrations.error_codes import IntegrationError
__version__ = "0.1.0"

__all__ = [
    "DBGuard",
    "DBGuardException",
    "StateMismatchError",
    "RowNotFoundError",
    "ConfigurationError",
    "FrameworkIntegration",
    "IntegrationError",
    "DjangoIntegration",
]

