from getpass import getpass

from app.database.database import SessionLocal
from app.models.users_models import Users
from app.models.tickets_models import Tickets
from app.models.comments_models import Comments
from app.auth.jwt import hash_password, bcrypt
from pydantic import TypeAdapter, EmailStr, ValidationError

validation = TypeAdapter(EmailStr)

def main():
    while True:
        try:
            name = input("Name: ")
            age = int(input("Age: "))
            email = validation.validate_python(input("Email: "))
            password = getpass("Password (min 8 chars): ")


            if len(password) < 8:
                print("Password too short")
                continue

            password_bytes = password.encode("utf-8")

            if len(password_bytes) > 72:
                print("Password too long")
                continue

            db = SessionLocal()
            try:
                existing = db.query(Users).filter((Users.email == email)
                ).first()

                if existing:
                    existing.role = "admin"
                    db.commit()
                    print(f"User '{existing.name}' promoted to admin")
                    return

                admin = Users(
                    name=name,
                    age=age,
                    email=email,
                    password_hash=hash_password(password),
                    role="admin",
                )
                db.add(admin)
                db.commit()
                print(f"Admin '{name}' created")
                return
            finally:
                db.close()
        except ValidationError:
            print("Invalid email")
        except ValueError:
            print("Age must be a valid number")


if __name__ == "__main__":
    main()