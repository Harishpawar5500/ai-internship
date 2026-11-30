"""Core OOP implementation for Book and Library with JSON persistence."""

from __future__ import annotations

import json
from pathlib import Path


class Book:
    """Represents a single book in a library."""

    def __init__(self, title: str, author: str, isbn: str, available: bool = True) -> None:
        cleaned_title = title.strip()
        cleaned_author = author.strip()
        cleaned_isbn = isbn.strip()

        if not cleaned_title or not cleaned_author or not cleaned_isbn:
            raise ValueError("Title, author, and ISBN must all be non-empty strings.")

        self.title = cleaned_title
        self.author = cleaned_author
        self.isbn = cleaned_isbn
        self.available = bool(available)

    def to_dict(self) -> dict[str, object]:
        """Serialize Book instance to a JSON-compatible dictionary."""
        return {
            "title": self.title,
            "author": self.author,
            "isbn": self.isbn,
            "available": self.available,
        }

    @classmethod
    def from_dict(cls, data: dict[str, object]) -> "Book":
        """Create a Book instance from a dictionary."""
        if not isinstance(data, dict):
            raise ValueError("Book record must be a dictionary.")
        return cls(
            title=str(data.get("title", "")),
            author=str(data.get("author", "")),
            isbn=str(data.get("isbn", "")),
            available=bool(data.get("available", True)),
        )

    def __repr__(self) -> str:
        status = "Available" if self.available else "Checked Out"
        return f"Book(title={self.title!r}, author={self.author!r}, isbn={self.isbn!r}, status={status})"


class Library:
    """Manages a collection of Book objects with JSON save/load support."""

    def __init__(self, name: str = "AI Internship Library") -> None:
        self.name = name.strip() or "AI Internship Library"
        self.books: list[Book] = []

    def add_book(self, book: Book) -> None:
        """Add a Book to the library; reject duplicate ISBNs."""
        if not isinstance(book, Book):
            raise TypeError("Expected a Book instance.")
        if any(existing.isbn == book.isbn for existing in self.books):
            raise ValueError(f"A book with ISBN '{book.isbn}' already exists.")
        self.books.append(book)

    def remove_book(self, isbn: str) -> bool:
        """Remove a book by ISBN. Returns True if removed, False if not found."""
        target_isbn = isbn.strip()
        for idx, book in enumerate(self.books):
            if book.isbn == target_isbn:
                self.books.pop(idx)
                return True
        return False

    def search_books(self, query: str) -> list[Book]:
        """Search books by case-insensitive match in title, author, or ISBN."""
        q = query.strip().lower()
        if not q:
            return []
        return [
            book
            for book in self.books
            if q in book.title.lower() or q in book.author.lower() or q in book.isbn.lower()
        ]

    def save_to_json(self, filepath: str | Path) -> None:
        """Save library books to a JSON file safely."""
        path = Path(filepath)
        file_handle = None
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            payload = {
                "library_name": self.name,
                "books": [book.to_dict() for book in self.books],
            }
            file_handle = open(path, "w", encoding="utf-8")
            json.dump(payload, file_handle, indent=2, ensure_ascii=False)
        except OSError as exc:
            raise RuntimeError(f"Failed to write library JSON to '{path}': {exc}") from exc
        finally:
            if file_handle is not None and not file_handle.closed:
                file_handle.close()

    def load_from_json(self, filepath: str | Path) -> None:
        """Load books from a JSON file, handling missing or corrupted files gracefully."""
        path = Path(filepath)
        file_handle = None
        try:
            if not path.exists():
                raise FileNotFoundError(f"Library data file not found: '{path}'")
            file_handle = open(path, "r", encoding="utf-8")
            data = json.load(file_handle)
            if not isinstance(data, dict) or not isinstance(data.get("books"), list):
                raise ValueError("Invalid JSON format: expected an object with a 'books' list.")

            loaded_books = [Book.from_dict(item) for item in data["books"]]
            if isinstance(data.get("library_name"), str) and data["library_name"].strip():
                self.name = data["library_name"].strip()
            self.books = loaded_books
        except (FileNotFoundError, json.JSONDecodeError, ValueError) as exc:
            raise RuntimeError(f"Could not load library from '{path}': {exc}") from exc
        finally:
            if file_handle is not None and not file_handle.closed:
                file_handle.close()
