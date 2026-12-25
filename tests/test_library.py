import pytest

from database import Base, get_engine, get_session_factory
from library import (
    add_author,
    add_book,
    get_all_books,
    get_book,
    update_book,
    delete_book
)


@pytest.fixture
def session(tmp_path):
    database_url = f"sqlite:///{tmp_path / 'test_library.db'}"
    engine = get_engine(database_url)

    Base.metadata.create_all(engine)

    Session = get_session_factory(engine)

    with Session() as db_session:
        yield db_session

    engine.dispose()


def create_author(session):
    return add_author(
        session,
        "Test Author",
        "author@example.com"
    )


def test_add_author(session):
    author = create_author(session)

    assert author.id is not None
    assert author.name == "Test Author"


def test_add_book(session):
    author = create_author(session)

    book = add_book(
        session,
        "Python Basics",
        author.id,
        "ISBN-001"
    )

    assert book.id is not None
    assert book.title == "Python Basics"
    assert book.author.name == "Test Author"


def test_author_book_relationship(session):
    author = create_author(session)

    add_book(session, "Book One", author.id)
    add_book(session, "Book Two", author.id)

    assert len(author.books) == 2


def test_empty_author_name(session):
    with pytest.raises(ValueError, match="Author name"):
        add_author(session, "", "test@example.com")


def test_duplicate_author_email(session):
    create_author(session)

    with pytest.raises(ValueError, match="already exists"):
        add_author(session, "Another Author", "author@example.com")


def test_invalid_author_for_book(session):
    with pytest.raises(ValueError, match="does not exist"):
        add_book(session, "Unknown Book", 999)


def test_update_book(session):
    author = create_author(session)
    book = add_book(session, "Old Title", author.id)

    updated = update_book(session, book.id, "New Title")

    assert updated.title == "New Title"


def test_delete_book(session):
    author = create_author(session)
    book = add_book(session, "Delete Me", author.id)

    delete_book(session, book.id)

    assert get_all_books(session) == []


def test_book_not_found(session):
    with pytest.raises(ValueError, match="not found"):
        get_book(session, 999)


def test_empty_book_title(session):
    author = create_author(session)

    with pytest.raises(ValueError, match="title"):
        add_book(session, "  ", author.id)


def test_duplicate_isbn(session):
    author = create_author(session)

    add_book(session, "First Book", author.id, "ISBN-100")

    with pytest.raises(ValueError, match="ISBN already exists"):
        add_book(session, "Second Book", author.id, "ISBN-100")


# ==========================================
# ADVANCED EDGE CASE TESTS - DAY 8
# ==========================================

@pytest.mark.parametrize(
    "name",
    ["", "   ", None, 123]
)
def test_invalid_author_names(session, name):
    with pytest.raises(ValueError, match="Author name"):
        add_author(session, name, "test@example.com")


@pytest.mark.parametrize(
    "email",
    ["invalid-email", "", 123, None]
)
def test_invalid_author_emails(session, email):
    with pytest.raises(ValueError, match="valid author email"):
        add_author(session, "Test Author", email)


def test_author_email_is_normalized(session):
    author = add_author(
        session,
        "  Test Author  ",
        "  TEST@EXAMPLE.COM  "
    )

    assert author.name == "Test Author"
    assert author.email == "test@example.com"


@pytest.mark.parametrize(
    "title",
    ["", "   ", None, 123]
)
def test_invalid_book_titles(session, title):
    author = create_author(session)

    with pytest.raises(ValueError, match="Book title"):
        add_book(session, title, author.id)


@pytest.mark.parametrize(
    "author_id",
    [0, -1, None, "1", True, 1.5]
)
def test_invalid_author_ids(session, author_id):
    with pytest.raises(ValueError, match="positive integer"):
        add_book(session, "Python Book", author_id)


@pytest.mark.parametrize(
    "isbn",
    ["", "   ", 123, True]
)
def test_invalid_isbn_values(session, isbn):
    author = create_author(session)

    with pytest.raises(ValueError, match="ISBN"):
        add_book(session, "Python Book", author.id, isbn)


def test_book_title_and_isbn_are_normalized(session):
    author = create_author(session)

    book = add_book(
        session,
        "  Python Advanced  ",
        author.id,
        "  ISBN-200  "
    )

    assert book.title == "Python Advanced"
    assert book.isbn == "ISBN-200"


@pytest.mark.parametrize(
    "book_id",
    [0, -1, None, "1", True, 1.5]
)
def test_invalid_book_ids(session, book_id):
    with pytest.raises(ValueError, match="positive integer"):
        get_book(session, book_id)


@pytest.mark.parametrize(
    "new_title",
    ["", "   ", None, 123]
)
def test_invalid_updated_book_titles(session, new_title):
    author = create_author(session)
    book = add_book(session, "Original Title", author.id)

    with pytest.raises(ValueError, match="New title"):
        update_book(session, book.id, new_title)


def test_update_nonexistent_book(session):
    with pytest.raises(ValueError, match="not found"):
        update_book(session, 999, "New Title")


def test_delete_nonexistent_book(session):
    with pytest.raises(ValueError, match="not found"):
        delete_book(session, 999)


def test_delete_book_returns_true(session):
    author = create_author(session)
    book = add_book(session, "Delete Test", author.id)

    result = delete_book(session, book.id)

    assert result is True


def test_get_all_books_empty_database(session):
    assert get_all_books(session) == []


def test_books_are_returned_in_id_order(session):
    author = create_author(session)

    first = add_book(session, "Book One", author.id)
    second = add_book(session, "Book Two", author.id)
    third = add_book(session, "Book Three", author.id)

    books = get_all_books(session)

    assert [book.id for book in books] == [
        first.id,
        second.id,
        third.id
    ]
