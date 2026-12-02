import json


class Book:
    """One book with a title, an author and a year."""

    def __init__(self, title, author, year):
        if not title or not author:
            raise ValueError("Title and author cannot be empty.")
        self.title = title.strip()
        self.author = author.strip()
        self.year = int(year)  # raises ValueError if year is not a number

    def to_dict(self):
        return {"title": self.title, "author": self.author, "year": self.year}

    @classmethod
    def from_dict(cls, data):
        return cls(data["title"], data["author"], data["year"])

    def __str__(self):
        return f"{self.title} by {self.author} ({self.year})"


class Library:
    """A collection of books that can be saved to and loaded from JSON."""

    def __init__(self):
        self.books = []

    def add_book(self, title, author, year):
        book = Book(title, author, year)
        self.books.append(book)
        return book

    def remove_book(self, title):
        for book in self.books:
            if book.title.lower() == title.strip().lower():
                self.books.remove(book)
                return True
        return False

    def search(self, keyword):
        keyword = keyword.lower()
        return [b for b in self.books
                if keyword in b.title.lower() or keyword in b.author.lower()]

    def save(self, filename):
        data = [b.to_dict() for b in self.books]
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)

    def load(self, filename):
        try:
            with open(filename, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.books = [Book.from_dict(item) for item in data]
            return True
        except FileNotFoundError:
            print(f"File '{filename}' not found. Library not changed.")
        except json.JSONDecodeError:
            print(f"File '{filename}' is not valid JSON. Library not changed.")
        except (KeyError, ValueError, TypeError):
            print(f"File '{filename}' has data in the wrong format.")
        return False
