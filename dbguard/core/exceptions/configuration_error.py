"""Configuration error exception for dbguard."""

from .base_guard_exception import BaseGuardException


class ConfigurationError(BaseGuardException):
    """Exception raised for errors in the configuration."""

    pass
