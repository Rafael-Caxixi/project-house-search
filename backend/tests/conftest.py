import os
import secrets
import subprocess
import sys
from collections.abc import AsyncGenerator, Callable
from pathlib import Path

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy import text, update
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from backend.app.core.database import get_session
from backend.app.main import app
from backend.app.modules.auth.models import User

ROOT = Path(__file__).resolve().parents[2]
TEST_DATABASE_URL = os.environ.get("TEST_DATABASE_URL", "")


def run_alembic(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "alembic", *args],
        cwd=ROOT,
        env={**os.environ, "DATABASE_URL": TEST_DATABASE_URL},
        capture_output=True,
        text=True,
    )


@pytest.fixture(scope="session")
def alembic() -> Callable[..., subprocess.CompletedProcess[str]]:
    if not TEST_DATABASE_URL:
        pytest.skip("TEST_DATABASE_URL is not set")
    # Tests erase every table, so refuse anything that is not clearly a test database.
    if not TEST_DATABASE_URL.rsplit("/", 1)[-1].endswith("_test"):
        pytest.exit("TEST_DATABASE_URL must point to a database whose name ends with _test")
    return run_alembic


@pytest.fixture(scope="session")
def migrated(alembic) -> None:
    result = alembic("upgrade", "head")
    assert result.returncode == 0, result.stderr


@pytest_asyncio.fixture
async def session_factory(migrated) -> AsyncGenerator[async_sessionmaker[AsyncSession], None]:
    engine = create_async_engine(TEST_DATABASE_URL, poolclass=NullPool)
    async with engine.begin() as connection:
        await connection.execute(text("TRUNCATE companies, users, properties CASCADE"))
    yield async_sessionmaker(engine, expire_on_commit=False)
    await engine.dispose()


@pytest_asyncio.fixture
async def session(session_factory) -> AsyncGenerator[AsyncSession, None]:
    async with session_factory() as current:
        yield current


@pytest_asyncio.fixture
async def client(session_factory) -> AsyncGenerator[AsyncClient, None]:
    async def override() -> AsyncGenerator[AsyncSession, None]:
        async with session_factory() as current:
            yield current

    app.dependency_overrides[get_session] = override
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as http:
        http.headers["User-Agent"] = "Mozilla/5.0 (test browser)"
        yield http
    app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def sign_up(client, session):
    """Registers an account and returns a browser-like client already signed in as it."""
    clients: list[AsyncClient] = []

    async def _sign_up(is_admin: bool = False, **extra) -> AsyncClient:
        http = AsyncClient(transport=ASGITransport(app=app), base_url="http://testserver")
        clients.append(http)
        email = f"person{len(clients)}@example.com"
        response = await http.post("/api/v1/auth/register", json={
            "full_name": "Pessoa Teste", "email": email, "password": secrets.token_urlsafe(16), **extra,
        })
        assert response.status_code == 201, response.text
        http.headers["X-CSRF-Token"] = http.cookies["morada_csrf"]
        if is_admin:
            await session.execute(update(User).where(User.email == email).values(is_admin=True))
            await session.commit()
        return http

    yield _sign_up
    for http in clients:
        await http.aclose()


@pytest.fixture
def make_person(sign_up):
    return sign_up


@pytest.fixture
def make_agency(sign_up):
    async def _make(name: str = "Alfa") -> AsyncClient:
        return await sign_up(account_type="company", company_name=name)
    return _make


@pytest_asyncio.fixture
async def admin(sign_up) -> AsyncClient:
    return await sign_up(is_admin=True)
