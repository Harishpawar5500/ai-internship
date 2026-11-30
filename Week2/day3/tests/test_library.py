"""Unit tests for Book and Library using pytest."""

import pytest
from library_app import Book, Library


def test_add_and_search_book() -> None:
    lib = Library("Test Library")
    b1 = Book("Deep Learning with Python", "Francois Chollet", "978-1617296864")
    b2 = Book("Designing Data-Intensive Applications", "Martin Kleppmann", "978-1449373320")

    lib.add_book(b1)
    lib.add_book(b2)

    results = lib.search_books("chollet")
    assert len(results) == 1
    assert results[0].isbn == "978-1617296864"


def test_save_and_load_json(tmp_path) -> None:
    json_file = tmp_path / "library_data.json"
    lib = Library("Saved Library")
    lib.add_book(Book("Clean Code", "Robert C. Martin", "978-0132350884"))
    lib.save_to_json(json_file)

    restored = Library("Empty Library")
    restored.load_from_json(json_file)

    assert restored.name == "Saved Library"
    assert len(restored.books) == 1
    assert restored.books[0].title == "Clean Code"
    assert lib.remove_book("978-0132350884") is True


def test_error_handling_missing_file_and_bad_input(tmp_path) -> None:
    lib = Library("Error Handling Library")

    # Bad input: empty title
    with pytest.raises(ValueError):
        Book("", "Author Name", "111-222")

    # Missing file on load
    missing_path = tmp_path / "does_not_exist.json"
    with pytest.raises(RuntimeError):
        lib.load_from_json(missing_path)
