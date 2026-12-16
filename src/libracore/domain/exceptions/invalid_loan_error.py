from libracore.domain.exceptions.domain_error import DomainError


class InvalidLoanError(DomainError):
    """Raised when a loan violates a business rule."""
