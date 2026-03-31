class ReveyesError(Exception):
    """Base exception for Reveyes SDK."""
    pass


class AuthenticationError(ReveyesError):
    """Raised when API key is invalid or disabled."""
    pass


class InsufficientCreditsError(ReveyesError):
    """Raised when account has insufficient credits."""
    def __init__(self, message: str, balance: int = 0, required: int = 0):
        super().__init__(message)
        self.balance = balance
        self.required = required


class BadParamsError(ReveyesError):
    """Raised when request parameters are invalid."""
    pass


class NotFoundError(ReveyesError):
    """Raised when a resource is not found."""
    pass


class ForbiddenError(ReveyesError):
    """Raised when access is denied."""
    pass


class APIError(ReveyesError):
    """Raised for generic API errors."""
    def __init__(self, message: str, code: int = -1):
        super().__init__(message)
        self.code = code
