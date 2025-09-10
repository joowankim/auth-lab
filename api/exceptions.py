class AuthLabError(Exception):
    """Custom exception for authentication errors in the lab environment."""
    pass


class DuplicatedError(AuthLabError):
    """Exception raised for duplicated entries."""
    pass
