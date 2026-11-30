API = "/api/v1"


async def test_gestion_de_usuarios(titular, mundo):
    r = await titular.post(
        f"{API}/usuarios",
        json={
            "nombre_completo": "Nueva",
            "correo": "nueva@x.mx",
            "contrasena": "Muy-Segura-2026",
            "rol": "proyectista",
        },
    )
    assert r.status_code == 201
    dup = await titular.post(
        f"{API}/usuarios",
        json={
            "nombre_completo": "Nueva",
            "correo": "NUEVA@x.mx",
            "contrasena": "Muy-Segura-2026",
            "rol": "proyectista",
        },
    )
    assert dup.status_code == 409
    debil = await titular.post(
        f"{API}/usuarios",
        json={"nombre_completo": "N", "correo": "n2@x.mx", "contrasena": "aaaaaaaaaaaa", "rol": "proyectista"},
    )
    assert debil.json()["codigo"] == "contrasena_debil"
    uid = r.json()["id"]
    assert (await titular.patch(f"{API}/usuarios/{uid}", json={"activo": False})).json()["activo"] is False
    yo = (await titular.get(f"{API}/auth/me")).json()["id"]
    assert (await titular.patch(f"{API}/usuarios/{yo}", json={"activo": False})).status_code == 400
    assert len((await titular.get(f"{API}/usuarios")).json()) == 3


async def test_usuario_desactivado_pierde_acceso(titular, proyectista, mundo):
    await titular.patch(f"{API}/usuarios/{mundo.proyectista.id}", json={"activo": False})
    assert (await proyectista.get(f"{API}/proyectos")).status_code == 401
