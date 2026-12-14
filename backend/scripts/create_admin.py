import asyncio
from getpass import getpass
from sqlalchemy import select
from backend.app.core.database import SessionFactory, engine
from backend.app.modules.auth.models import User
from backend.app.modules.auth.security import hash_password

async def create_admin() -> None:
    full_name = input("Administrator full name: ").strip()
    email = input("Administrator email: ").strip().lower()
    password = getpass("Password (minimum 12 characters): ")
    confirmation = getpass("Confirm password: ")
    if len(full_name) < 2:
        raise SystemExit("A valid full name is required.")
    if len(password) < 12 or len(password) > 128:
        raise SystemExit("Password must contain between 12 and 128 characters.")
    if password != confirmation:
        raise SystemExit("Passwords do not match.")

    async with SessionFactory() as session:
        existing = await session.scalar(select(User.id).where(User.email == email))
        if existing:
            raise SystemExit("An account with this email already exists.")
        session.add(User(
            full_name=full_name,
            email=email,
            password_hash=hash_password(password),
            account_type="individual",
            is_admin=True,
        ))
        await session.commit()
    print("Administrator account created.")

async def run() -> None:
    try:
        await create_admin()
    finally:
        await engine.dispose()

def main() -> None:
    asyncio.run(run())

if __name__ == "__main__":
    main()
