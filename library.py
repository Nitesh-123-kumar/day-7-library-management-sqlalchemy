from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from models import Author, Book


def add_author(session, name, email):
    if not isinstance(name, str) or not name.strip():
        raise ValueError("Author name cannot be empty")

    if not isinstance(email, str) or "@" not in email:
        raise ValueError("Enter a valid author email")

    author = Author(
        name=name.strip(),
        email=email.strip().lower()
    )

    try:
        session.add(author)
        session.commit()
        session.refresh(author)
        return author
    except IntegrityError:
        session.rollback()
        raise ValueError("Author email already exists")


def add_book(session, title, author_id, isbn=None):
    if not isinstance(title, str) or not title.strip():
        raise ValueError("Book title cannot be empty")

    if isinstance(author_id, bool) or not isinstance(author_id, int) or author_id < 1:
        raise ValueError("Author ID must be a positive integer")

    if isbn is not None:
        if not isinstance(isbn, str) or not isbn.strip():
            raise ValueError("ISBN must be non-empty text or None")
        isbn = isbn.strip()

    author = session.get(Author, author_id)

    if author is None:
        raise ValueError("Author does not exist")

    book = Book(
        title=title.strip(),
        author_id=author_id,
        isbn=isbn
    )

    try:
        session.add(book)
        session.commit()
        session.refresh(book)
        return book
    except IntegrityError:
        session.rollback()
        raise ValueError("ISBN already exists")


def get_all_books(session):
    statement = select(Book).order_by(Book.id)
    return list(session.scalars(statement).all())


def get_book(session, book_id):
    if isinstance(book_id, bool) or not isinstance(book_id, int) or book_id < 1:
        raise ValueError("Book ID must be a positive integer")

    book = session.get(Book, book_id)

    if book is None:
        raise ValueError("Book not found")

    return book


def update_book(session, book_id, new_title):
    book = get_book(session, book_id)

    if not isinstance(new_title, str) or not new_title.strip():
        raise ValueError("New title cannot be empty")

    book.title = new_title.strip()
    session.commit()
    session.refresh(book)

    return book


def delete_book(session, book_id):
    book = get_book(session, book_id)

    session.delete(book)
    session.commit()

    return True