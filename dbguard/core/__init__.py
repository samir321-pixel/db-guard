"""DBGuard core module - verification logic and exceptions."""

from .exceptions import ConfigurationError, RowNotFoundError, StateMismatchError
from .state_validator import StateValidator
