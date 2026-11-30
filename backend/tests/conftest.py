import os

os.environ.setdefault("DATABASE_URL", "postgresql+asyncpg://p17:p17@localhost:5432/redactor_test")
os.environ["CORREO_BACKEND"] = "consola"
os.environ["ENTORNO"] = "test"

from dataclasses import dataclass  # noqa: E402

import httpx  # noqa: E402
import pytest  # noqa: E402
from alembic.config import Config  # noqa: E402
from sqlalchemy import text  # noqa: E402

from alembic import command  # noqa: E402
from app import correo  # noqa: E402
from app.db import SessionLocal, engine  # noqa: E402
from app.main import app  # noqa: E402
from app.models import Despacho, Rol, Usuario  # noqa: E402
from app.routers.auth import limitador_login  # noqa: E402
from app.security import hashear  # noqa: E402

CONTRASENA = "Prueba-Segura-2026"
_HASH = hashear(CONTRASENA)
TABLAS = [
    "comentario",
    "borrador",
    "proyecto",
    "machote",
    "parciales",
    "firmante",
    "auditoria",
    "sesion",
    "usuario",
    "despacho",
]


@pytest.fixture(scope="session", autouse=True)
def esquema():
    base = os.path.join(os.path.dirname(__file__), "..")
    cfg = Config(os.path.join(base, "alembic.ini"))
    cfg.set_main_option("script_location", os.path.join(base, "alembic"))
    cfg.attributes["url"] = os.environ["DATABASE_URL"]
    command.downgrade(cfg, "base")
    command.upgrade(cfg, "head")
    yield


@pytest.fixture(autouse=True)
async def limpiar(monkeypatch):
    async with engine.begin() as c:
        await c.execute(text("ALTER TABLE auditoria DISABLE TRIGGER USER"))
        await c.execute(text(f"TRUNCATE {', '.join(TABLAS)} CASCADE"))
        await c.execute(text("ALTER TABLE auditoria ENABLE TRIGGER USER"))
    limitador_login.reiniciar()
    correo.BANDEJA.clear()
    yield


@dataclass
class Mundo:
    despacho: Despacho
    titular: Usuario
    proyectista: Usuario
    ajeno: Usuario


@pytest.fixture
async def mundo() -> Mundo:
    async with SessionLocal() as db:
        d1, d2 = Despacho(nombre="Juzgado 1"), Despacho(nombre="Juzgado ajeno")
        db.add_all([d1, d2])
        await db.flush()
        ab = Usuario(
            despacho_id=d1.id, nombre_completo="Titular", correo="ti@x.mx", contrasena_hash=_HASH, rol=Rol.titular
        )
        asi = Usuario(
            despacho_id=d1.id,
            nombre_completo="Proyectista",
            correo="pr@x.mx",
            contrasena_hash=_HASH,
            rol=Rol.proyectista,
        )
        aj = Usuario(
            despacho_id=d2.id, nombre_completo="Ajeno", correo="aj@x.mx", contrasena_hash=_HASH, rol=Rol.titular
        )
        db.add_all([ab, asi, aj])
        await db.flush()
        await db.commit()
        return Mundo(d1, ab, asi, aj)


async def _cliente_para(correo_: str) -> httpx.AsyncClient:
    c = httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="https://test", timeout=60)
    r = await c.post("/api/v1/auth/login", json={"correo": correo_, "contrasena": CONTRASENA})
    assert r.status_code == 200, r.text
    c.headers["Authorization"] = f"Bearer {r.json()['access_token']}"
    return c


@pytest.fixture
async def anonimo():
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="https://test") as c:
        yield c


@pytest.fixture
async def titular(mundo):
    c = await _cliente_para("ti@x.mx")
    yield c
    await c.aclose()


@pytest.fixture
async def proyectista(mundo):
    c = await _cliente_para("pr@x.mx")
    yield c
    await c.aclose()


@pytest.fixture
async def ajeno(mundo):
    c = await _cliente_para("aj@x.mx")
    yield c
    await c.aclose()
