from typing import get_type_hints

from libracore.application.interfaces.book_repository import BookRepository
from libracore.application.interfaces.loan_repository import LoanRepository
from libracore.application.interfaces.reader_repository import ReaderRepository
from libracore.application.interfaces.unit_of_work import UnitOfWork


def test_unit_of_work_is_a_protocol() -> None:
    assert hasattr(UnitOfWork, "__protocol_attrs__") or hasattr(
        UnitOfWork, "_is_protocol"
    )


def test_unit_of_work_defines_commit_and_rollback() -> None:
    assert callable(getattr(UnitOfWork, "commit", None))
    assert callable(getattr(UnitOfWork, "rollback", None))


def test_unit_of_work_exposes_all_repositories() -> None:
    annotations = get_type_hints(UnitOfWork)

    assert annotations["books"] is BookRepository
    assert annotations["readers"] is ReaderRepository
    assert annotations["loans"] is LoanRepository
