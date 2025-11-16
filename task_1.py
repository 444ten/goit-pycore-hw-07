from collections import UserDict
from datetime import datetime, timedelta

# ---------------------------
# Классы полей
# ---------------------------
class Field:
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return str(self.value)

class Name(Field):
    pass

class Phone(Field):
    def __init__(self, value: str):
        self.validate(value)
        super().__init__(value)

    @staticmethod
    def validate(value: str):
        if not (value.isdigit() and len(value) == 10):
            raise ValueError("Phone number must contain exactly 10 digits")

class Birthday(Field):
    def __init__(self, value: str):
        try:
            self.value = datetime.strptime(value, "%d.%m.%Y").date()
        except ValueError:
            raise ValueError("Invalid date format. Use DD.MM.YYYY")

# ---------------------------
# Класс записи контакта
# ---------------------------
class Record:
    def __init__(self, name: str):
        self.name = Name(name)
        self.phones: list[Phone] = []
        self.birthday: Birthday | None = None

    def add_phone(self, phone: str):
        phone_obj = Phone(phone)
        self.phones.append(phone_obj)

    def edit_phone(self, old_phone: str, new_phone: str):
        for p in self.phones:
            if p.value == old_phone:
                Phone.validate(new_phone)
                p.value = new_phone
                return True
        return False

    def add_birthday(self, birthday: str):
        self.birthday = Birthday(birthday)

    def days_to_birthday(self):
        if not self.birthday:
            return None
        today = datetime.now().date()
        next_birthday = self.birthday.value.replace(year=today.year)
        if next_birthday < today:
            next_birthday = next_birthday.replace(year=today.year + 1)
        return (next_birthday - today).days

    def __str__(self):
        phones = ", ".join(p.value for p in self.phones) if self.phones else "N/A"
        bday = self.birthday.value.strftime("%d.%m.%Y") if self.birthday else "N/A"
        return f"{self.name.value}: Phones: {phones}, Birthday: {bday}"

# ---------------------------
# Адресная книга
# ---------------------------
class AddressBook(UserDict):
    def add_record(self, record: Record):
        self.data[record.name.value] = record

    def find(self, name: str) -> Record | None:
        return self.data.get(name)

    def get_upcoming_birthdays(self, days=7):
        today = datetime.today().date()
        end_date = today + timedelta(days=days)
        upcoming = []

        for record in self.data.values():
            if not record.birthday:
                continue

            birthday = record.birthday.value
            wish_day = birthday.replace(year=today.year)
            if wish_day < today:
                wish_day = wish_day.replace(year=today.year + 1)

            delta = (wish_day - today).days
            if 0 <= delta <= days:
                # Перенос поздравления с выходных на понедельник
                if wish_day.weekday() == 5:  # суббота
                    wish_day += timedelta(days=2)
                elif wish_day.weekday() == 6:  # воскресенье
                    wish_day += timedelta(days=1)

                upcoming.append({
                    "name": record.name.value,
                    "congratulation_date": wish_day.strftime("%d.%m.%Y")
                })
        return upcoming

# ---------------------------
# Декоратор для обработки ошибок
# ---------------------------
def input_error(func):
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except ValueError as e:
            return f"ValueError: {e}"
        except IndexError:
            return "Not enough arguments."
        except KeyError:
            return "No such contact."
    return wrapper

# ---------------------------
# Функции-обработчики команд
# ---------------------------
@input_error
def add_contact(args, book: AddressBook):
    if len(args) < 2:
        raise IndexError
    name, phone = args
    record = book.find(name)
    message = "Contact updated."
    if not record:
        record = Record(name)
        book.add_record(record)
        message = "Contact added."
    record.add_phone(phone)
    return message

@input_error
def change_contact(args, book: AddressBook):
    if len(args) < 3:
        raise IndexError
    name, old_phone, new_phone = args
    record = book.find(name)
    if not record:
        raise KeyError
    if record.edit_phone(old_phone, new_phone):
        return "Phone updated."
    return "Old phone not found."

@input_error
def show_phone(args, book: AddressBook):
    name = args[0]
    record = book.find(name)
    if not record:
        raise KeyError
    return ", ".join(p.value for p in record.phones) if record.phones else "No phones"

@input_error
def add_birthday(args, book: AddressBook):
    if len(args) < 2:
        raise IndexError
    name, bday = args
    record = book.find(name)
    if not record:
        raise KeyError
    record.add_birthday(bday)
    return "Birthday added."

@input_error
def show_birthday(args, book: AddressBook):
    name = args[0]
    record = book.find(name)
    if not record:
        raise KeyError
    if not record.birthday:
        return "Birthday not set."
    return record.birthday.value.strftime("%d.%m.%Y")

@input_error
def birthdays(args, book: AddressBook):
    upcoming = book.get_upcoming_birthdays()
    if not upcoming:
        return "No upcoming birthdays in the next week."
    return "\n".join(f"{u['name']} - {u['congratulation_date']}" for u in upcoming)

@input_error
def show_all(args, book: AddressBook):
    if not book.data:
        return "No contacts."
    return "\n".join(str(r) for r in book.data.values())

# ---------------------------
# Парсер команд
# ---------------------------
def parse_input(user_input: str):
    parts = user_input.strip().split()
    if not parts:
        return None, []
    return parts[0].lower(), parts[1:]

# ---------------------------
# Основная функция бота
# ---------------------------
def main():
    book = AddressBook()
    print("Welcome to the assistant bot!")
    while True:
        user_input = input("Enter a command: ")
        command, args = parse_input(user_input)

        if not command:
            print("Please enter a command.")
            continue

        if command in ["close", "exit"]:
            print("Good bye!")
            break
        elif command == "hello":
            print("How can I help you?")
        elif command == "add":
            print(add_contact(args, book))
        elif command == "change":
            print(change_contact(args, book))
        elif command == "phone":
            print(show_phone(args, book))
        elif command == "all":
            print(show_all(args, book))
        elif command == "add-birthday":
            print(add_birthday(args, book))
        elif command == "show-birthday":
            print(show_birthday(args, book))
        elif command == "birthdays":
            print(birthdays(args, book))
        else:
            print("Invalid command.")

# ---------------------------
# Тестовый запуск (для проверки)
# ---------------------------
def test_bot():
    book = AddressBook()

    alice = Record("Alice")
    alice.add_phone("1234567890")
    alice.add_birthday("20.11.1990")
    book.add_record(alice)

    bob = Record("Bob")
    bob.add_phone("0987654321")
    bob.add_birthday("18.11.1985")
    book.add_record(bob)

    john = Record("John")
    john.add_phone("1112223333")
    book.add_record(john)

    print("=== All Contacts ===")
    print(show_all([], book))

    print("\n=== Show Birthday ===")
    print("Alice:", show_birthday(["Alice"], book))
    print("John:", show_birthday(["John"], book))

    print("\n=== Upcoming Birthdays ===")
    print(birthdays([], book))

if __name__ == "__main__":
    main()
    # test_bot()
