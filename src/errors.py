"""API exceptions. Each maps to one HTTP status and a machine-readable code."""


class ApiError(Exception):
    status_code = 500
    code = "internal_error"

    def __init__(self, message, details=None, code=None):
        super().__init__(message)
        self.message = message
        self.details = details or []
        if code:
            self.code = code


class ValidationError(ApiError):
    """Malformed input (missing fields, bad formats)."""
    status_code = 400
    code = "validation_error"


class NotFoundError(ApiError):
    status_code = 404
    code = "not_found"


class BusinessRuleError(ApiError):
    """Well-formed request that breaks a business rule (past, closed, inactive...)."""
    status_code = 422
    code = "business_rule_violation"


class ConflictError(ApiError):
    """Request conflicts with current state (slot taken, already cancelled)."""
    status_code = 409
    code = "conflict"
