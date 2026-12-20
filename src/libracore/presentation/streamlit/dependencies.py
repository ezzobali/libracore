from dataclasses import dataclass

from libracore.application.use_cases.archive_book import ArchiveBook
from libracore.application.use_cases.archive_reader import ArchiveReader
from libracore.application.use_cases.create_book import CreateBook
from libracore.application.use_cases.create_loan import CreateLoan
from libracore.application.use_cases.create_reader import CreateReader
from libracore.application.use_cases.get_book_loan_history import (
    GetBookLoanHistory,
)
from libracore.application.use_cases.get_overdue_loans import GetOverdueLoans
from libracore.application.use_cases.get_reader_loan_history import (
    GetReaderLoanHistory,
)
from libracore.application.use_cases.list_books import ListBooks
from libracore.application.use_cases.list_loans import ListLoans
from libracore.application.use_cases.list_readers import ListReaders
from libracore.application.use_cases.restore_book import RestoreBook
from libracore.application.use_cases.restore_reader import RestoreReader
from libracore.application.use_cases.return_book import ReturnBook
from libracore.application.use_cases.search_books import SearchBooks
from libracore.application.use_cases.search_readers import SearchReaders
from libracore.application.use_cases.update_book import UpdateBook
from libracore.application.use_cases.update_reader import UpdateReader
from libracore.bootstrap import ApplicationContainer
from libracore.domain.services.loan_policy import LoanPolicy
from libracore.infrastructure.time.system_clock import SystemClock


@dataclass(frozen=True, slots=True)
class BookUseCases:
    """Provide the book-related application use cases."""

    list_books: ListBooks
    search_books: SearchBooks
    create_book: CreateBook
    update_book: UpdateBook
    archive_book: ArchiveBook
    restore_book: RestoreBook


def create_book_use_cases(
    container: ApplicationContainer,
) -> BookUseCases:
    """Build book use cases using the application container."""

    return BookUseCases(
        list_books=ListBooks(container.unit_of_work_factory),
        search_books=SearchBooks(container.unit_of_work_factory),
        create_book=CreateBook(container.unit_of_work_factory),
        update_book=UpdateBook(container.unit_of_work_factory),
        archive_book=ArchiveBook(container.unit_of_work_factory),
        restore_book=RestoreBook(container.unit_of_work_factory),
    )


@dataclass(frozen=True, slots=True)
class ReaderUseCases:
    list_readers: ListReaders
    search_readers: SearchReaders
    create_reader: CreateReader
    update_reader: UpdateReader
    archive_reader: ArchiveReader
    restore_reader: RestoreReader


def create_reader_use_cases(
    container: ApplicationContainer,
) -> ReaderUseCases:
    return ReaderUseCases(
        list_readers=ListReaders(container.unit_of_work_factory),
        search_readers=SearchReaders(container.unit_of_work_factory),
        create_reader=CreateReader(container.unit_of_work_factory),
        update_reader=UpdateReader(container.unit_of_work_factory),
        archive_reader=ArchiveReader(container.unit_of_work_factory),
        restore_reader=RestoreReader(container.unit_of_work_factory),
    )


@dataclass(frozen=True, slots=True)
class LoanUseCases:
    list_loans: ListLoans
    list_books: ListBooks
    list_readers: ListReaders
    create_loan: CreateLoan
    return_book: ReturnBook
    get_overdue_loans: GetOverdueLoans
    get_reader_loan_history: GetReaderLoanHistory
    get_book_loan_history: GetBookLoanHistory


def create_loan_use_cases(
    container: ApplicationContainer,
) -> LoanUseCases:
    return LoanUseCases(
        list_loans=ListLoans(container.unit_of_work_factory),
        list_books=ListBooks(container.unit_of_work_factory),
        list_readers=ListReaders(container.unit_of_work_factory),
        create_loan=CreateLoan(
            container.unit_of_work_factory,
            LoanPolicy(),
            SystemClock(),
        ),
        return_book=ReturnBook(
            container.unit_of_work_factory,
            SystemClock(),
        ),
        get_overdue_loans=GetOverdueLoans(
            container.unit_of_work_factory,
            SystemClock(),
        ),
        get_reader_loan_history=GetReaderLoanHistory(
            container.unit_of_work_factory,
        ),
        get_book_loan_history=GetBookLoanHistory(
            container.unit_of_work_factory,
        ),
    )
