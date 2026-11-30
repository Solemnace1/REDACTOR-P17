"""Servidor central: machotes, firmantes con diseño, proyectos, revisión, aprobación y Word."""

import io

from docx import Document

from tests.test_motor import resp_designacion

API = "/api/v1"


async def _firmante(c, genero="f", **diseno):
    r = await c.post(
        f"{API}/firmantes",
        json={
            "nombre": "Lizbeth Chávez Jurado" if genero == "f" else "Arturo Medina Solís",
            "genero": genero,
            "cargo": "Jueza de Control" if genero == "f" else "Juez de Control",
            "diseno": diseno,
        },
    )
    assert r.status_code == 201, r.text
    return r.json()


async def _machote(c, clave="designacion_defensor"):
    lista = (await c.get(f"{API}/machotes")).json()
    assert len(lista) == 13
    return next(m for m in lista if m["clave"] == clave)


async def test_flujo_completo(titular, proyectista, ajeno, mundo):
    jueza = await _firmante(titular, fuente="Book Antiqua", interlineado=1.5)
    assert jueza["diseno"]["fuente"] == "Book Antiqua"
    m = await _machote(proyectista)
    detalle = (await proyectista.get(f"{API}/machotes/{m['id']}")).json()
    assert detalle["preguntas"][0]["id"] == "causa" and len(detalle["variantes"]) == 3

    # Vista previa sin guardar
    vp = await proyectista.post(
        f"{API}/machotes/vista-previa",
        json={"machote_id": m["id"], "respuestas": resp_designacion(), "firmante_id": jueza["id"]},
    )
    assert vp.status_code == 200 and len(vp.json()) == 3

    # Crear
    r = await proyectista.post(
        f"{API}/proyectos",
        json={
            "machote_id": m["id"],
            "firmante_id": jueza["id"],
            "respuestas": resp_designacion(),
            "escrito": "oficio sobre ZULEMA ORTIZ BARRÓN",
        },
    )
    assert r.status_code == 201, r.text
    p = r.json()
    assert p["estado"] == "borrador" and len(p["borradores"]) == 3 and p["diseno_efectivo"]["fuente"] == "Book Antiqua"
    assert "ZULEMA ORTIZ BARRÓN" in p["borradores"][0]["texto"]
    pid = p["id"]

    # Otro juzgado no lo ve
    assert (await ajeno.get(f"{API}/proyectos/{pid}")).status_code == 404

    # Enviar sin elegir variante → 409
    assert (await proyectista.post(f"{API}/proyectos/{pid}/enviar", json={"version": p["version"]})).json()[
        "codigo"
    ] == "sin_variante"
    p = (
        await proyectista.post(f"{API}/proyectos/{pid}/elegir", json={"variante": "estandar", "version": p["version"]})
    ).json()

    # Editar a mano crea versión 2 y se puede comparar
    texto = p["borradores"][0]["texto"].replace("Téngase por recibido", "Se tiene por recibido")
    p = (
        await proyectista.post(
            f"{API}/proyectos/{pid}/borradores", json={"variante": "estandar", "texto": texto, "version": p["version"]}
        )
    ).json()
    assert p["borradores"][0]["numero"] == 2 and p["borradores"][0]["origen"] == "editado"
    d = (await proyectista.get(f"{API}/proyectos/{pid}/comparar", params={"a": "estandar:1", "b": "estandar:2"})).json()
    assert d["agregadas"] == 2 and d["quitadas"] == 1
    d = (await proyectista.get(f"{API}/proyectos/{pid}/comparar", params={"a": "estandar", "b": "breve"})).json()
    assert d["quitadas"] > 50
    assert len((await proyectista.get(f"{API}/proyectos/{pid}/borradores/estandar/historial")).json()) == 2

    # Version vieja → 409
    assert (
        await proyectista.post(f"{API}/proyectos/{pid}/elegir", json={"variante": "breve", "version": 1})
    ).status_code == 409

    # Enviar → el proyectista no puede aprobar
    p = (
        await proyectista.post(
            f"{API}/proyectos/{pid}/enviar", json={"version": p["version"], "comentario": "Listo para firma"}
        )
    ).json()
    assert p["estado"] == "en_revision" and p["comentarios"][0]["texto"] == "Listo para firma"
    assert (await proyectista.post(f"{API}/proyectos/{pid}/aprobar", json={"version": p["version"]})).status_code == 403
    assert (
        await proyectista.post(
            f"{API}/proyectos/{pid}/borradores", json={"variante": "estandar", "texto": "x", "version": p["version"]}
        )
    ).json()["codigo"] == "no_editable"

    # Devolver exige comentario
    assert (await titular.post(f"{API}/proyectos/{pid}/devolver", json={"version": p["version"]})).status_code == 422
    p = (
        await titular.post(
            f"{API}/proyectos/{pid}/devolver", json={"version": p["version"], "comentario": "Corrige la fecha"}
        )
    ).json()
    assert p["estado"] == "devuelto"

    # Cambiar respuestas regenera (fecha del acuerdo antes de la recepción → error de revisión)
    malas = resp_designacion(fecha_acuerdo="2026-09-01")
    p = (await proyectista.patch(f"{API}/proyectos/{pid}", json={"respuestas": malas, "version": p["version"]})).json()
    assert p["estado"] == "borrador"
    assert any(h["codigo"] == "fecha_posterior" for h in p["borradores"][0]["hallazgos"])
    p = (await proyectista.post(f"{API}/proyectos/{pid}/enviar", json={"version": p["version"]})).json()
    r = await titular.post(f"{API}/proyectos/{pid}/aprobar", json={"version": p["version"]})
    assert r.status_code == 422 and r.json()["codigo"] == "revision_con_errores"

    # Corregir y aprobar
    p = (
        await titular.post(
            f"{API}/proyectos/{pid}/devolver", json={"version": p["version"], "comentario": "Sigue mal la fecha"}
        )
    ).json()
    p = (
        await proyectista.patch(
            f"{API}/proyectos/{pid}", json={"respuestas": resp_designacion(), "version": p["version"]}
        )
    ).json()
    p = (await proyectista.post(f"{API}/proyectos/{pid}/enviar", json={"version": p["version"]})).json()
    r = await titular.post(f"{API}/proyectos/{pid}/aprobar", json={"version": p["version"]})
    if r.status_code == 409 and r.json()["codigo"] == "revision_con_avisos":
        r = await titular.post(f"{API}/proyectos/{pid}/aprobar", json={"version": p["version"], "aceptar_avisos": True})
    assert r.status_code == 200, r.text
    p = r.json()
    assert p["estado"] == "aprobado" and p["texto_final"]

    # Word: aprobado sin marca y con el diseño de la jueza; una variante sale como borrador
    w = await proyectista.get(f"{API}/proyectos/{pid}/word")
    assert w.status_code == 200 and "BORRADOR" not in w.headers["content-disposition"]
    doc = Document(io.BytesIO(w.content))
    assert doc.paragraphs[2].runs[0].font.name == "Book Antiqua"
    w = await proyectista.get(f"{API}/proyectos/{pid}/word", params={"variante": "breve"})
    assert "_BORRADOR" in w.headers["content-disposition"]

    # Cambiar el diseño solo de este proyecto
    p = (
        await proyectista.patch(
            f"{API}/proyectos/{pid}", json={"diseno": {"fuente": "Calibri"}, "version": p["version"]}
        )
    ).json()
    assert p["diseno_efectivo"]["fuente"] == "Calibri"

    # Panel, listado y bitácora
    panel = (await titular.get(f"{API}/proyectos/panel")).json()
    assert panel["por_estado"]["aprobado"] == 1
    assert (await proyectista.get(f"{API}/proyectos", params={"q": "1067"})).json()["total"] == 1
    acciones = [a["accion"] for a in (await titular.get(f"{API}/auditoria", params={"proyecto_id": pid})).json()]
    assert {"crear", "enviar_revision", "devolver", "aprobar", "descargar_word"} <= set(acciones)
    assert (await proyectista.get(f"{API}/auditoria")).status_code == 403

    # Eliminar (solo titular)
    assert (await proyectista.delete(f"{API}/proyectos/{pid}")).status_code == 403
    assert (await titular.delete(f"{API}/proyectos/{pid}")).status_code == 204
    assert (await titular.get(f"{API}/proyectos/{pid}")).status_code == 404


async def test_machotes_editables_y_validados(titular, proyectista):
    m = await _machote(titular)
    det = (await titular.get(f"{API}/machotes/{m['id']}")).json()
    variantes = det["variantes"]
    variantes[1]["plantilla"] = "{{#si causa}}sin cerrar"
    r = await titular.patch(f"{API}/machotes/{m['id']}", json={"variantes": variantes, "version": det["version"]})
    assert r.status_code == 422 and r.json()["codigo"] == "plantilla_invalida"
    assert (
        await proyectista.patch(f"{API}/machotes/{m['id']}", json={"nombre": "X", "version": det["version"]})
    ).status_code == 403
    nuevo = {
        "clave": "propio",
        "nombre": "Acuerdo propio",
        "preguntas": [{"id": "causa", "tipo": "texto", "etiqueta": "Causa", "requerido": True}],
        "variantes": [
            {"clave": "unica", "nombre": "Única", "plantilla": "{{>encabezado}}Causa {{causa}}.\n\n{{>firma}}"}
        ],
    }
    r = await titular.post(f"{API}/machotes", json=nuevo)
    assert r.status_code == 201
    vp = (
        await titular.post(f"{API}/machotes/vista-previa", json={"machote": nuevo, "respuestas": {"causa": "1/2026"}})
    ).json()
    assert "Causa 1/2026" in vp[0]["texto"]
    malo = {**nuevo, "preguntas": [{"id": "x y", "tipo": "texto", "etiqueta": "X"}]}
    assert (await titular.post(f"{API}/machotes", json=malo)).status_code == 422
    assert (
        await titular.post(f"{API}/machotes/extraer", json={"texto": "causa penal 12/2026 delito de robo."})
    ).json()["causa"] == "12/2026"
    assert (await titular.post(f"{API}/machotes/vista-previa", json={"respuestas": {}})).status_code == 422


async def test_parciales_firmantes_juzgado(titular, proyectista):
    par = (await titular.get(f"{API}/parciales")).json()
    assert "notificaciones" in par["bloques"]
    par["bloques"]["firma"] = "Firma {{firmante_NOMBRE}}."
    assert (await titular.put(f"{API}/parciales", json=par)).status_code == 200
    par["bloques"]["firma"] = "{{#si x}}"
    assert (await titular.put(f"{API}/parciales", json={**par, "version": 2})).status_code == 422
    f = await _firmante(titular, genero="m")
    r = await titular.patch(
        f"{API}/firmantes/{f['id']}", json={"diseno": {"fuente": "Garamond", "tamano": 13}, "version": f["version"]}
    )
    assert r.json()["diseno"]["fuente"] == "Garamond"
    assert (await titular.patch(f"{API}/firmantes/{f['id']}", json={"activo": False, "version": 1})).status_code == 409
    assert len((await proyectista.get(f"{API}/firmantes")).json()) == 1
    assert (
        await proyectista.post(f"{API}/firmantes", json={"nombre": "Otro Juez", "genero": "m", "cargo": "Juez"})
    ).status_code == 403
    j = (await titular.patch(f"{API}/juzgado", json={"ciudad": "CIUDAD JUÁREZ, CHIHUAHUA"})).json()
    assert j["ciudad"] == "CIUDAD JUÁREZ, CHIHUAHUA"
    assert set((await proyectista.get(f"{API}/disenos")).json()) == {"juzgado", "compacto", "clasico"}
    assert (await proyectista.patch(f"{API}/juzgado", json={"ciudad": "X"})).status_code == 403


async def test_seed():
    import seed

    await seed.main()
