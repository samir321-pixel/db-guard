

from .base_guard_exception import BaseGuardException

class ConfigurationError(BaseGuardException):
    """Raised when DBGuard configuration is invalid or missing."""
    pass
