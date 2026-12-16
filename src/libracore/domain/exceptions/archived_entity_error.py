from libracore.domain.exceptions.domain_error import DomainError


class ArchivedEntityError(DomainError):
    """Raised when an archived entity is used in an operation."""
