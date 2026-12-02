from db.database import initialize_database
from ui.cli import run


def main():
    initialize_database()
    run()


if __name__ == "__main__":
    main()
