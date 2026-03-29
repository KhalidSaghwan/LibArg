#!/usr/bin/env python3
"""
LibArg - Personal Book Library Manager

A CLI-based tool to catalog, search, and track book collections.
Supports tracking books as: read, currently reading, and want to read.
"""

import argparse
import json
import os
from datetime import datetime
from typing import Optional


DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "library.json")


def load_library() -> dict:
    """Load the library data from JSON file."""
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return {"books": []}


def save_library(library: dict) -> None:
    """Save the library data to JSON file."""
    with open(DATA_FILE, "w") as f:
        json.dump(library, f, indent=2)


def get_next_id(library: dict) -> int:
    """Get the next available book ID."""
    if not library["books"]:
        return 1
    return max(book["id"] for book in library["books"]) + 1


def add_book(
    title: str,
    author: str,
    status: str = "want_to_read",
    isbn: Optional[str] = None,
    year: Optional[int] = None,
    notes: Optional[str] = None,
) -> dict:
    """Add a new book to the library."""
    library = load_library()
    
    book = {
        "id": get_next_id(library),
        "title": title,
        "author": author,
        "status": status,
        "isbn": isbn,
        "year": year,
        "notes": notes or "",
        "date_added": datetime.now().isoformat(),
        "date_modified": datetime.now().isoformat(),
        "rating": None,
        "date_finished": None,
    }
    
    library["books"].append(book)
    save_library(library)
    return book


def list_books(status: Optional[str] = None, search: Optional[str] = None) -> list:
    """List books with optional filtering by status or search term."""
    library = load_library()
    books = library["books"]
    
    if status:
        books = [b for b in books if b["status"] == status]
    
    if search:
        search_lower = search.lower()
        books = [
            b for b in books
            if search_lower in b["title"].lower() or search_lower in b["author"].lower()
        ]
    
    return books


def get_book(book_id: int) -> Optional[dict]:
    """Get a specific book by ID."""
    library = load_library()
    for book in library["books"]:
        if book["id"] == book_id:
            return book
    return None


def update_book(
    book_id: int,
    title: Optional[str] = None,
    author: Optional[str] = None,
    status: Optional[str] = None,
    isbn: Optional[str] = None,
    year: Optional[int] = None,
    notes: Optional[str] = None,
    rating: Optional[int] = None,
) -> Optional[dict]:
    """Update an existing book."""
    library = load_library()
    
    for book in library["books"]:
        if book["id"] == book_id:
            if title is not None:
                book["title"] = title
            if author is not None:
                book["author"] = author
            if status is not None:
                book["status"] = status
                if status == "read":
                    book["date_finished"] = datetime.now().isoformat()
                elif status != "read":
                    book["date_finished"] = None
            if isbn is not None:
                book["isbn"] = isbn
            if year is not None:
                book["year"] = year
            if notes is not None:
                book["notes"] = notes
            if rating is not None:
                if rating < 1 or rating > 5:
                    raise ValueError("Rating must be between 1 and 5")
                book["rating"] = rating
            
            book["date_modified"] = datetime.now().isoformat()
            save_library(library)
            return book
    
    return None


def delete_book(book_id: int) -> bool:
    """Delete a book from the library."""
    library = load_library()
    
    for i, book in enumerate(library["books"]):
        if book["id"] == book_id:
            del library["books"][i]
            save_library(library)
            return True
    
    return False


def format_book(book: dict) -> str:
    """Format a book for display."""
    status_icons = {
        "read": "✓",
        "reading": "📖",
        "want_to_read": "○",
    }
    icon = status_icons.get(book["status"], "?")
    
    parts = [f"[{book['id']}] {icon} {book['title']} by {book['author']}"]
    
    if book.get("year"):
        parts.append(f"({book['year']})")
    
    if book.get("rating"):
        parts.append(f"★{'★' * (book['rating'] - 1)}{'☆' * (5 - book['rating'])}")
    
    if book.get("status") == "read" and book.get("date_finished"):
        finished_date = book["date_finished"][:10]
        parts.append(f"[Finished: {finished_date}]")
    
    return " ".join(parts)


def print_books(books: list) -> None:
    """Print a list of books."""
    if not books:
        print("No books found.")
        return
    
    for book in books:
        print(format_book(book))
    
    print(f"\nTotal: {len(books)} book(s)")


def print_stats() -> None:
    """Print library statistics."""
    library = load_library()
    books = library["books"]
    
    total = len(books)
    read = sum(1 for b in books if b["status"] == "read")
    reading = sum(1 for b in books if b["status"] == "reading")
    want_to_read = sum(1 for b in books if b["status"] == "want_to_read")
    
    rated = [b for b in books if b.get("rating")]
    avg_rating = sum(b["rating"] for b in rated) / len(rated) if rated else 0
    
    print("\n=== Library Statistics ===")
    print(f"Total books:     {total}")
    print(f"Read:            {read}")
    print(f"Currently reading: {reading}")
    print(f"Want to read:    {want_to_read}")
    
    if rated:
        print(f"Average rating:  {avg_rating:.1f}/5")


def main():
    parser = argparse.ArgumentParser(
        description="LibArg - Personal Book Library Manager",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s add "The Great Gatsby" "F. Scott Fitzgerald"
  %(prog)s list --status read
  %(prog)s search "Gatsby"
  %(prog)s update 1 --status read --rating 5
  %(prog)s stats
        """,
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # Add command
    add_parser = subparsers.add_parser("add", help="Add a new book")
    add_parser.add_argument("title", help="Book title")
    add_parser.add_argument("author", help="Book author")
    add_parser.add_argument(
        "-s", "--status",
        choices=["read", "reading", "want_to_read"],
        default="want_to_read",
        help="Reading status (default: want_to_read)",
    )
    add_parser.add_argument("-i", "--isbn", help="ISBN number")
    add_parser.add_argument("-y", "--year", type=int, help="Publication year")
    add_parser.add_argument("-n", "--notes", help="Notes about the book")
    
    # List command
    list_parser = subparsers.add_parser("list", help="List books")
    list_parser.add_argument(
        "-s", "--status",
        choices=["read", "reading", "want_to_read"],
        help="Filter by status",
    )
    
    # Search command
    search_parser = subparsers.add_parser("search", help="Search books")
    search_parser.add_argument("query", help="Search query (title or author)")
    
    # Update command
    update_parser = subparsers.add_parser("update", help="Update a book")
    update_parser.add_argument("id", type=int, help="Book ID")
    update_parser.add_argument("-t", "--title", help="New title")
    update_parser.add_argument("-a", "--author", help="New author")
    update_parser.add_argument(
        "-s", "--status",
        choices=["read", "reading", "want_to_read"],
        help="New status",
    )
    update_parser.add_argument("-i", "--isbn", help="New ISBN")
    update_parser.add_argument("-y", "--year", type=int, help="New publication year")
    update_parser.add_argument("-n", "--notes", help="New notes")
    update_parser.add_argument(
        "-r", "--rating",
        type=int,
        choices=[1, 2, 3, 4, 5],
        help="Rating (1-5 stars)",
    )
    
    # Delete command
    delete_parser = subparsers.add_parser("delete", help="Delete a book")
    delete_parser.add_argument("id", type=int, help="Book ID to delete")
    
    # Stats command
    subparsers.add_parser("stats", help="Show library statistics")
    
    args = parser.parse_args()
    
    if args.command == "add":
        book = add_book(
            title=args.title,
            author=args.author,
            status=args.status,
            isbn=args.isbn,
            year=args.year,
            notes=args.notes,
        )
        print(f"Added: {format_book(book)}")
    
    elif args.command == "list":
        books = list_books(status=args.status)
        print_books(books)
    
    elif args.command == "search":
        books = list_books(search=args.query)
        print_books(books)
    
    elif args.command == "update":
        try:
            book = update_book(
                book_id=args.id,
                title=args.title,
                author=args.author,
                status=args.status,
                isbn=args.isbn,
                year=args.year,
                notes=args.notes,
                rating=args.rating,
            )
            if book:
                print(f"Updated: {format_book(book)}")
            else:
                print(f"Book with ID {args.id} not found.")
        except ValueError as e:
            print(f"Error: {e}")
    
    elif args.command == "delete":
        if delete_book(args.id):
            print(f"Deleted book with ID {args.id}.")
        else:
            print(f"Book with ID {args.id} not found.")
    
    elif args.command == "stats":
        print_stats()
    
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
