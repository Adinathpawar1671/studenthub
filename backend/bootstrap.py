"""Create the first administrator without default credentials."""
import argparse
import os
from getpass import getpass
from backend.database import Base, engine, SessionLocal
from backend.models import User, UserRole
from backend.auth import get_password_hash


def create_admin(username: str, password: str, ignore_existing: bool = False) -> None:
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        if db.query(User).filter(User.role == UserRole.SUPER_ADMIN).first():
            if ignore_existing:
                print("Administrator already exists; skipping bootstrap.")
                return
            raise SystemExit("Administrator already exists; use an authorized recovery procedure.")
        if not 3 <= len(username) <= 50 or not 12 <= len(password.encode()) <= 72:
            raise SystemExit("Invalid username or password length")
        db.add(User(username=username, password_hash=get_password_hash(password), role=UserRole.SUPER_ADMIN))
        db.commit()
        print(f"Created administrator account '{username}'.")


def main():
    parser = argparse.ArgumentParser(description="Bootstrap the initial StudentHub administrator.")
    parser.add_argument(
        "--from-env",
        action="store_true",
        help="Read BOOTSTRAP_ADMIN_USERNAME and BOOTSTRAP_ADMIN_PASSWORD from environment variables (no-op if unset or admin exists).",
    )
    args = parser.parse_args()

    if args.from_env:
        username = os.getenv("BOOTSTRAP_ADMIN_USERNAME", "").strip()
        password = os.getenv("BOOTSTRAP_ADMIN_PASSWORD", "")
        if not username or not password:
            print("BOOTSTRAP_ADMIN_USERNAME / BOOTSTRAP_ADMIN_PASSWORD not set; skipping bootstrap.")
            return
        create_admin(username, password, ignore_existing=True)
        return

    username = input("Administrator username: ").strip()
    password = getpass("Password (12–72 UTF-8 bytes): ")
    create_admin(username, password, ignore_existing=False)


if __name__ == "__main__":
    main()
