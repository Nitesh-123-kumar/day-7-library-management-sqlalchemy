from database import load_config, get_engine, get_session_factory
from library import (
    add_author,
    add_book,
    get_all_books,
    update_book,
    delete_book
)


def main():
    print("=" * 45)
    print("     LIBRARY MANAGEMENT SYSTEM")
    print("        SQLAlchemy ORM")
    print("=" * 45)

    try:
        config = load_config()

        print(f"\nApplication: {config['application_name']}")

        engine = get_engine(config["database_url"])
        Session = get_session_factory(engine)

        with Session() as session:

            while True:
                print("\n1. Add Author")
                print("2. Add Book")
                print("3. View All Books")
                print("4. Update Book")
                print("5. Delete Book")
                print("6. Exit")

                choice = input("\nEnter your choice: ").strip()

                try:
                    if choice == "1":
                        name = input("Author name: ")
                        email = input("Author email: ")

                        author = add_author(session, name, email)
                        print(f"Author added successfully! ID: {author.id}")

                    elif choice == "2":
                        title = input("Book title: ")
                        author_id = int(input("Author ID: "))
                        isbn = input("ISBN (optional): ").strip() or None

                        book = add_book(session, title, author_id, isbn)
                        print(f"Book added successfully! ID: {book.id}")

                    elif choice == "3":
                        books = get_all_books(session)

                        if not books:
                            print("No books found.")
                        else:
                            for book in books:
                                print(
                                    f"ID: {book.id} | "
                                    f"Title: {book.title} | "
                                    f"Author: {book.author.name} | "
                                    f"ISBN: {book.isbn or 'N/A'}"
                                )

                    elif choice == "4":
                        book_id = int(input("Book ID: "))
                        title = input("New title: ")

                        book = update_book(session, book_id, title)
                        print(f"Book updated: {book.title}")

                    elif choice == "5":
                        book_id = int(input("Book ID: "))

                        delete_book(session, book_id)
                        print("Book deleted successfully.")

                    elif choice == "6":
                        print("Thank you for using Library Management System!")
                        break

                    else:
                        print("Invalid choice. Select 1 to 6.")

                except (ValueError, TypeError) as error:
                    print(f"Error: {error}")

        engine.dispose()

    except (OSError, ValueError, KeyError) as error:
        print(f"Application error: {error}")


if __name__ == "__main__":
    main()