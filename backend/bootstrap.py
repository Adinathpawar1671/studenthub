"""Create the first administrator without default credentials."""
from getpass import getpass
from backend.database import Base, engine, SessionLocal
from backend.models import User, UserRole
from backend.auth import get_password_hash

def main():
    Base.metadata.create_all(engine)
    username = input('Administrator username: ').strip()
    password = getpass('Password (12–72 UTF-8 bytes): ')
    if not 3 <= len(username) <= 50 or not 12 <= len(password.encode()) <= 72:
        raise SystemExit('Invalid username or password length')
    with SessionLocal() as db:
        if db.query(User).filter(User.role == UserRole.SUPER_ADMIN).first():
            raise SystemExit('Administrator already exists; use an authorized recovery procedure.')
        db.add(User(username=username, password_hash=get_password_hash(password), role=UserRole.SUPER_ADMIN))
        db.commit()
if __name__ == '__main__':
    main()
