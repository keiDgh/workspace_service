import asyncio
from sqlalchemy import select

from src.backend.app.db.session import async_session 
from src.backend.app.db.models import User, Role

from argon2 import PasswordHasher

from datetime import time, UTC

ph = PasswordHasher()

async def seed_data():
    async with async_session() as session:

        query = select(Role).limit(1)
        role = (await session.execute(query)).scalar_one_or_none()

        if role:
            print("Data is seeded")
            return

        role_viewer = Role(
            role="viewer", 
            create=False, 
            update=False, 
            delete=False, 
            update_all=False, 
            delete_all=False, 
            manage_roles=False
        )
        role_member = Role(
            role="member", 
            create=True, 
            update=True, 
            delete=True, 
            update_all=False, 
            delete_all=False, 
            manage_roles=False
        )
        role_manager = Role(
            role="manager", 
            create=True, 
            update=True, 
            delete=True, 
            update_all=True, 
            delete_all=True, 
            manage_roles=False
        )
        role_admin = Role(
            role="admin", 
            create=True, 
            update=True, 
            delete=True, 
            update_all=True, 
            delete_all=True, 
            manage_roles=True
        )

        user_viewer = User(
            name="viewer", 
            email="viewer@email.com",
            password_hash=ph.hash("viewer_password"), 
            role_id=1, 
        )
        user_member = User(
            name="member", 
            email="member@email.com",
            password_hash=ph.hash("member_password"), 
            role_id=2, 
        )
        user_manager = User(
            name="manager", 
            email="manager@email.com",
            password_hash=ph.hash("manager_password"), 
            role_id=3, 
        )
        user_admin = User(
            name="admin", 
            email="admin@email.com",
            password_hash=ph.hash("admin_password"), 
            role_id=4, 
        )
        # user_viewer, user_admin, user_manager, user_member])

        try:
            session.add_all([role_viewer, role_member, role_manager, role_admin])
            await session.flush()
            session.add_all([user_viewer, user_member, user_manager, user_admin])
            await session.commit()

        except Exception as e:
            await session.rollback()
            print("Something went wrong", e)

        else:
            print("Initial data is seeded with sucess")

if __name__ == "__main__":
    asyncio.run(seed_data())