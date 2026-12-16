from libracore.domain.exceptions.domain_error import DomainError


class BookNotAvailableError(DomainError):
    """Raised when a book is already borrowed or unavailable."""
