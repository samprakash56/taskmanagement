
from getpass import getpass

from sqlalchemy.exc import SQLAlchemyError

from taskmanagement.database.database import SessionLocal
from taskmanagement.models.user import User, UserRole
from taskmanagement.core.security import hash_password


def create_admin():

    db = SessionLocal()

    try:
        employee_id = "EMP000001"

        # Check whether this employee ID already exists
        existing_user = db.query(User).filter(
            User.employee_id == employee_id
        ).first()

        if existing_user:
            print("Employee ID EMP000001 already exists.")
            return

        full_name = input("Enter admin name: ").strip()
        email = input("Enter admin email: ").strip().lower()

        # Check duplicate email
        existing_email = db.query(User).filter(
            User.email == email
        ).first()

        if existing_email:
            print("This email is already registered.")
            return

        password = getpass("Enter temporary password: ")
        confirm_password = getpass("Confirm temporary password: ")

        if password != confirm_password:
            print("Passwords do not match.")
            return

        if len(password) < 8:
            print("Password must contain at least 8 characters.")
            return

        admin = User(
            employee_id=employee_id,
            full_name=full_name,
            email=email,
            password_hash=hash_password(password),
            role=UserRole.ADMIN,
            is_active=True,
            must_change_password=False
        )

        db.add(admin)
        db.commit()

        print("\nAdmin account created successfully!")
        print("Employee ID:", employee_id)
        print("Email:", email)
        print("Role: ADMIN")
        print("Must change password: True")

    except SQLAlchemyError as error:
        db.rollback()
        print("Database error:", error)

    finally:
        db.close()


if __name__ == "__main__":
    create_admin()


