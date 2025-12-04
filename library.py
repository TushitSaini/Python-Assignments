import json
from pathlib import Path

# -------------------------------
# Book Class
# -------------------------------
class Book:
    def __init__(self, title, author, isbn, status="available"):
        self.title = title
        self.author = author
        self.isbn = isbn
        self.status = status

    def __str__(self):
        return f"{self.title} | {self.author} | {self.isbn} | {self.status}"

    def to_dict(self):
        return {
            "title": self.title,
            "author": self.author,
            "isbn": self.isbn,
            "status": self.status
        }

    def issue(self):
        if self.status == "available":
            self.status = "issued"
            return True
        return False

    def return_book(self):
        if self.status == "issued":
            self.status = "available"
            return True
        return False


# -------------------------------
# Library Inventory Class
# -------------------------------
class LibraryInventory:
    def __init__(self, storage_path="books.json"):
        self.storage_path = Path(storage_path)
        self.books = []
        self.load_from_file()

    def add_book(self, book):
        self.books.append(book)
        self.save_to_file()

    def search_by_title(self, title):
        return [b for b in self.books if title.lower() in b.title.lower()]

    def search_by_isbn(self, isbn):
        for b in self.books:
            if b.isbn == isbn:
                return b
        return None

    def display_all(self):
        return [str(b) for b in self.books]

    def save_to_file(self):
        with self.storage_path.open("w") as f:
            json.dump([b.to_dict() for b in self.books], f, indent=2)

    def load_from_file(self):
        if not self.storage_path.exists():
            return
        with self.storage_path.open("r") as f:
            try:
                data = json.load(f)
                for item in data:
                    self.books.append(Book(**item))
            except:
                self.books = []


# -------------------------------
# Menu / CLI
# -------------------------------
def menu():
    inv = LibraryInventory()

    while True:
        print("\n===== Library Inventory Manager =====")
        print("1. Add Book")
        print("2. Issue Book")
        print("3. Return Book")
        print("4. Search Book")
        print("5. View All Books")
        print("6. Exit")

        choice = input("Enter choice: ").strip()

        # 1. Add book
        if choice == "1":
            t = input("Title: ")
            a = input("Author: ")
            i = input("ISBN: ")

            inv.add_book(Book(t, a, i))
            print("Book Added Successfully.")

        # 2. Issue book
        elif choice == "2":
            i = input("Enter ISBN: ")
            b = inv.search_by_isbn(i)

            if b and b.issue():
                inv.save_to_file()
                print("Book Issued.")
            else:
                print("Book Not Available.")

        # 3. Return book
        elif choice == "3":
            i = input("Enter ISBN: ")
            b = inv.search_by_isbn(i)

            if b and b.return_book():
                inv.save_to_file()
                print("Book Returned.")
            else:
                print("Book Not Issued.")

        # 4. Search book
        elif choice == "4":
            t = input("Enter title or ISBN: ")

            b = inv.search_by_isbn(t)
            if b:
                print(b)
            else:
                results = inv.search_by_title(t)
                if results:
                    for x in results:
                        print(x)
                else:
                    print("No matching book found.")

        # 5. View all books
        elif choice == "5":
            print("\n--- All Books ---")
            for book in inv.display_all():
                print(book)

        # 6. Exit
        elif choice == "6":
            print("Exiting Library Inventory Manager...")
            break

        else:
            print("Invalid choice. Please try again.")


menu()
