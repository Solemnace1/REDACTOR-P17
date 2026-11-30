"""Machotes con los que arranca un juzgado: los acuerdos más frecuentes del Juzgado de Control
en el sistema penal acusatorio. El titular puede editarlos o crear otros desde la aplicación.

`python -m app.cli machotes` escribe ../data/machotes.json, que usa la demo; una prueba revisa
que el archivo esté al día."""

PERSONA_MP = {
    "id": "mp",
    "tipo": "personas",
    "etiqueta": "Agente del Ministerio Público",
    "campos": ["nombre", "genero", "correo"],
    "calidad": {"m": "Agente del Ministerio Público", "f": "Agente del Ministerio Público"},
    "notificar": "correo",
    "grupo": "Partes",
}
PERSONA_DEFENSOR = {
    "id": "defensor",
    "tipo": "personas",
    "etiqueta": "Defensor",
    "campos": ["nombre", "genero", "correo"],
    "calidad": {"m": "Defensor Público Penal", "f": "Defensora Pública Penal"},
    "notificar": "correo",
    "grupo": "Partes",
}
PERSONA_IMPUTADOS = {
    "id": "imputados",
    "tipo": "personas",
    "etiqueta": "Imputados",
    "multiple": True,
    "campos": ["nombre", "genero", "domicilio", "telefono"],
    "calidad": {"m": "imputado", "f": "imputada", "mp": "imputados", "fp": "imputadas"},
    "notificar": "personal",
    "grupo": "Partes",
    "requerido": True,
}
PERSONA_VICTIMAS = {
    "id": "victimas",
    "tipo": "personas",
    "etiqueta": "Víctimas",
    "genero_gramatical": "f",  # "la víctima", aunque sea un hombre
    "multiple": True,
    "campos": ["nombre", "genero", "domicilio", "telefono"],
    "calidad": {"m": "víctima", "f": "víctima", "mp": "víctimas", "fp": "víctimas"},
    "notificar": "personal",
    "grupo": "Partes",
}
PERSONA_ASESOR = {
    "id": "asesor",
    "tipo": "personas",
    "etiqueta": "Asesor jurídico de la víctima",
    "campos": ["nombre", "genero", "domicilio", "telefono"],
    "calidad": {"m": "asesor jurídico de la víctima", "f": "asesora jurídica de la víctima"},
    "notificar": "personal",
    "grupo": "Partes",
    "ayuda": "Opcional.",
}
CORREO_DEFENSORIA = {
    "id": "correo_defensoria",
    "tipo": "correo",
    "etiqueta": "Correo de la Defensoría Pública Penal",
    "notificar": "correo",
    "destinatario": "Instituto de Defensoría Pública Penal",
    "por_defecto": "defensoria.control@ejemplo.gob.mx",
    "grupo": "Notificaciones",
}

ESTRADOS = (
    "__En la inteligencia de que, en caso de no lograr la notificación de manera personal o vía telefónica, a pesar de haber "
    "acudido al domicilio o realizado la llamada al menos en tres ocasiones, en diferentes días y horarios, o si el oficial "
    "notificador advierte que el domicilio está deshabitado o que hubo cambio de domicilio, deberá realizarse la notificación "
    "a través de ESTRADOS, sin perjuicio de dejar bajo la puerta principal del inmueble, de ser posible, copia de la presente "
    "notificación; lo anterior de conformidad con el artículo 82, fracción II, en relación con los numerales 85 y 89 del "
    "Código Nacional de Procedimientos Penales.__\n\n"
)

PARCIALES = {
    "encabezado": "**{{#si numero_acuerdo}}{{numero_acuerdo}}{{/si}}{{#no numero_acuerdo}}____{{/no}}.- {{rubro}}:**\n\n"
    "**{{ciudad}}, A {{fecha_acuerdo|letra|mayus}}.**\n\n",
    "notificaciones": "**NOTIFÍQUESE.-**\n\n"
    "{{#si hay_notif_correo}}**1. Vía correo electrónico:**\n\n{{#cada notif_correo}}1.{{n}}. {{texto}}.\n\n{{/cada}}{{/si}}"
    "{{#si hay_notif_personal}}**{{#si hay_notif_correo}}2{{/si}}{{#no hay_notif_correo}}1{{/no}}. De manera personal:**\n\n"
    "{{#cada notif_personal}}{{#si hay_notif_correo}}2{{/si}}{{#no hay_notif_correo}}1{{/no}}.{{n}}. {{texto}}\n\n{{/cada}}{{/si}}"
    "Lo anterior, de conformidad con los artículos 82, fracción I, incisos b) y d), 83, 87 y 91 del Código Nacional de "
    "Procedimientos Penales.\n\n{{#si hay_notif_personal}}" + ESTRADOS + "{{/si}}",
    "notificaciones_breve": "**NOTIFÍQUESE.-** {{#cada notif_correo}}{{texto_min}}; {{/cada}}{{#cada notif_personal}}{{texto_min}} {{/cada}}"
    "Lo anterior, con fundamento en los artículos 82 y 83 del Código Nacional de Procedimientos Penales.\n\n",
    "firma": "Así lo acordó y firma electrónicamente {{firmante_lic}} **{{firmante_NOMBRE}}**, {{firmante_cargo}}.\n\n{{#si iniciales}}{{iniciales|minus}}{{/si}}\n",
}

COMUNES = [
    {
        "id": "causa",
        "tipo": "texto",
        "etiqueta": "Causa penal",
        "requerido": True,
        "ayuda": "Por ejemplo, 2833/2026.",
        "grupo": "Datos del acuerdo",
    },
    {
        "id": "fecha_acuerdo",
        "tipo": "fecha",
        "etiqueta": "Fecha del acuerdo",
        "requerido": True,
        "grupo": "Datos del acuerdo",
    },
    {
        "id": "numero_acuerdo",
        "tipo": "texto",
        "etiqueta": "Número de acuerdo",
        "ayuda": "Déjalo vacío si se asigna al firmar.",
        "grupo": "Datos del acuerdo",
    },
    {"id": "firmante", "tipo": "firmante", "etiqueta": "Quién firma", "requerido": True, "grupo": "Datos del acuerdo"},
    {
        "id": "iniciales",
        "tipo": "texto",
        "etiqueta": "Iniciales de quien proyecta",
        "ayuda": "Van al pie del acuerdo.",
        "grupo": "Datos del acuerdo",
    },
]

AUDIENCIA_OPCIONAL = [
    {
        "id": "audiencia_fecha",
        "tipo": "fecha",
        "etiqueta": "Fecha de la audiencia",
        "ayuda": "Solo si eliges el borrador que señala audiencia.",
        "grupo": "Audiencia (opcional)",
    },
    {"id": "audiencia_hora", "tipo": "hora", "etiqueta": "Hora de la audiencia", "grupo": "Audiencia (opcional)"},
]

RECEPCION = [
    {
        "id": "fecha_recepcion",
        "tipo": "fecha",
        "etiqueta": "Fecha en que se recibió",
        "requerido": True,
        "grupo": "Escrito u oficio",
    },
    {
        "id": "hora_recepcion",
        "tipo": "hora",
        "etiqueta": "Hora en que se recibió",
        "requerido": True,
        "grupo": "Escrito u oficio",
    },
]

MACHOTES = [
    {
        "clave": "designacion_defensor",
        "nombre": "Designación de defensor público",
        "descripcion": "La Defensoría informa qué defensor público llevará la defensa del imputado.",
        "preguntas": [
            *RECEPCION,
            {
                "id": "oficio",
                "tipo": "texto",
                "etiqueta": "Número de oficio de la Defensoría",
                "ayuda": "Por ejemplo, CUC/0260/09/2026.",
                "grupo": "Escrito u oficio",
            },
            {
                "id": "coordinador",
                "tipo": "personas",
                "etiqueta": "Quién firma el oficio",
                "campos": ["nombre", "genero"],
                "calidad": {
                    "m": "Coordinador de Defensores Penales del Área de Control",
                    "f": "Coordinadora de Defensores Penales del Área de Control",
                },
                "grupo": "Escrito u oficio",
            },
            {**PERSONA_DEFENSOR, "etiqueta": "Defensor público designado", "requerido": True},
            PERSONA_IMPUTADOS,
            {"id": "delito", "tipo": "texto", "etiqueta": "Delito", "requerido": True, "grupo": "Causa"},
            {
                "id": "plazo_vencido",
                "tipo": "sino",
                "etiqueta": "¿Venció el plazo que se dio para nombrar defensor particular?",
                "grupo": "Causa",
            },
            {
                "id": "fecha_proveido_plazo",
                "tipo": "fecha",
                "etiqueta": "Fecha del proveído que dio el plazo",
                "mostrar_si": {"id": "plazo_vencido", "valor": True},
                "grupo": "Causa",
            },
            {
                "id": "audiencia_pendiente",
                "tipo": "sino",
                "etiqueta": "¿Hay una audiencia ya señalada?",
                "grupo": "Causa",
            },
            {
                "id": "audiencia_tipo",
                "tipo": "texto",
                "etiqueta": "Tipo de audiencia",
                "por_defecto": "control judicial",
                "mostrar_si": {"id": "audiencia_pendiente", "valor": True},
                "grupo": "Causa",
            },
            {
                "id": "audiencia_fecha",
                "tipo": "fecha",
                "etiqueta": "Fecha de la audiencia",
                "mostrar_si": {"id": "audiencia_pendiente", "valor": True},
                "grupo": "Causa",
            },
            {
                "id": "audiencia_hora",
                "tipo": "hora",
                "etiqueta": "Hora de la audiencia",
                "mostrar_si": {"id": "audiencia_pendiente", "valor": True},
                "grupo": "Causa",
            },
            PERSONA_MP,
            CORREO_DEFENSORIA,
        ],
        "variantes": [
            {
                "clave": "estandar",
                "nombre": "Estándar",
                "descripcion": "Con antecedentes, fundamento y notificaciones numeradas.",
                "rubro": "DESIGNACIÓN DE {{defensor_calidad|mayus}}",
                "plantilla": "{{>encabezado}}Téngase por recibido a las {{hora_recepcion|hora}} del día {{fecha_recepcion|letra}} el oficio número "
                "**{{oficio}}**, signado por {{coordinador_lic}} {{coordinador_nombre}}, {{coordinador_calidad}} del Instituto de Defensoría "
                "Pública del Poder Judicial del Estado, mediante el cual, en atención a la solicitud de este Juzgado, informa que "
                "{{defensor_lic}} **{{defensor_NOMBRE}}** será quien lleve la defensa técnica {{imputados_del}} {{imputados_cc}} "
                "{{imputados_nombres}}, dentro de la causa penal número **{{causa}}**, por el delito de **{{delito|mayus}}**.\n\n"
                "{{#si plazo_vencido}}Toda vez que ha transcurrido el término concedido en proveído de fecha {{fecha_proveido_plazo|letra}} "
                "sin que {{imputados_el}} designara{{#si imputados_plural}}n{{/si}} defensor particular, y {{/si}}{{#no plazo_vencido}}Por lo tanto, {{/no}}"
                "con fundamento en el artículo 20, apartado B, fracción VIII, de la Constitución Política de los Estados Unidos Mexicanos, "
                "así como en los artículos 17, 121 y 122 del Código Nacional de Procedimientos Penales, se tiene a {{defensor_lic}} "
                "**{{defensor_NOMBRE}}** como {{defensor_calidad}} {{imputados_del}}, señalando como medio para recibir notificaciones "
                "su correo electrónico institucional [{{defensor_correo}}].\n\n"
                "{{#si audiencia_pendiente}}Se hace del conocimiento de las partes que continúan señaladas las **{{audiencia_hora|hora}} del día "
                "{{audiencia_fecha|letra}}** para que tenga verificativo la audiencia de {{audiencia_tipo}}, en las instalaciones de este "
                "Tribunal{{#si domicilio_tribunal}}, ubicado en {{domicilio_tribunal}}{{/si}}.\n\n{{/si}}"
                "{{>notificaciones}}{{>firma}}",
            },
            {
                "clave": "breve",
                "nombre": "Breve",
                "descripcion": "Un solo párrafo de acuerdo y notificación compacta.",
                "rubro": "DESIGNACIÓN DE {{defensor_calidad|mayus}}",
                "plantilla": "{{>encabezado}}Por recibido el oficio **{{oficio}}** de la Defensoría Pública. Con fundamento en los artículos 20, apartado B, "
                "fracción VIII, de la Constitución Federal, 17, 121 y 122 del Código Nacional de Procedimientos Penales, se tiene a "
                "{{defensor_lic}} **{{defensor_NOMBRE}}** como {{defensor_calidad}} de {{imputados_nombres}} en la causa penal **{{causa}}**, "
                "con correo electrónico [{{defensor_correo}}] para recibir notificaciones."
                "{{#si audiencia_pendiente}} Subsiste la audiencia de {{audiencia_tipo}} señalada para las {{audiencia_hora|hora}} del "
                "{{audiencia_fecha|letra}}.{{/si}}\n\n{{>notificaciones_breve}}{{>firma}}",
            },
            {
                "clave": "requerimiento",
                "nombre": "Con requerimiento",
                "descripcion": "Además requiere a la defensa que comparezca a la audiencia con la carpeta.",
                "rubro": "DESIGNACIÓN DE {{defensor_calidad|mayus}} Y REQUERIMIENTO",
                "plantilla": "{{>encabezado}}Téngase por recibido a las {{hora_recepcion|hora}} del día {{fecha_recepcion|letra}} el oficio número "
                "**{{oficio}}**, signado por {{coordinador_lic}} {{coordinador_nombre}}, {{coordinador_calidad}}, mediante el cual informa que "
                "{{defensor_lic}} **{{defensor_NOMBRE}}** asume la defensa técnica de {{imputados_nombres}} en la causa penal **{{causa}}**, "
                "por el delito de **{{delito|mayus}}**.\n\n"
                "Con fundamento en el artículo 20, apartado B, fracción VIII, de la Constitución Política de los Estados Unidos Mexicanos, y "
                "17, 121 y 122 del Código Nacional de Procedimientos Penales, se tiene a {{defensor_lic}} **{{defensor_NOMBRE}}** como "
                "{{defensor_calidad}} {{imputados_del}}. Se le requiere para que, dentro del término de tres días, se imponga de los registros "
                "de la carpeta administrativa{{#si audiencia_pendiente}} y comparezca a la audiencia de {{audiencia_tipo}} señalada para las "
                "**{{audiencia_hora|hora}} del día {{audiencia_fecha|letra}}**{{/si}}, a fin de garantizar una defensa técnica adecuada.\n\n"
                "{{>notificaciones}}{{>firma}}",
            },
        ],
    },
    {
        "clave": "sobreseimiento",
        "nombre": "Sobreseimiento por prescripción",
        "descripcion": "La defensa pide el sobreseimiento total porque prescribió la acción penal.",
        "preguntas": [
            *RECEPCION,
            {**PERSONA_DEFENSOR, "etiqueta": "Quién promueve (defensor)", "requerido": True},
            {
                "id": "fundamento_promovente",
                "tipo": "texto",
                "etiqueta": "Artículos que invoca el promovente",
                "por_defecto": "los artículos 92, fracción IX, 105 y 108 del Código Penal del Estado",
                "grupo": "Escrito u oficio",
            },
            PERSONA_IMPUTADOS,
            {"id": "delito", "tipo": "texto", "etiqueta": "Delito", "requerido": True, "grupo": "Causa"},
            {
                "id": "articulo_pena",
                "tipo": "texto",
                "etiqueta": "Artículo que sanciona el delito",
                "ayuda": "Por ejemplo, 223, fracción III.",
                "grupo": "Causa",
            },
            {"id": "victima_nombre", "tipo": "texto", "etiqueta": "Víctima (nombre)", "grupo": "Causa"},
            {
                "id": "fecha_hechos",
                "tipo": "fecha",
                "etiqueta": "Fecha de los hechos",
                "requerido": True,
                "grupo": "Causa",
            },
            {
                "id": "fecha_sustraccion",
                "tipo": "fecha",
                "etiqueta": "Fecha en que se declaró sustraído de la justicia",
                "grupo": "Causa",
            },
            {
                "id": "fecha_orden",
                "tipo": "fecha",
                "etiqueta": "Fecha de la orden de aprehensión (si hay)",
                "grupo": "Causa",
            },
            {
                "id": "pena_min_meses",
                "tipo": "numero",
                "etiqueta": "Pena mínima (meses de prisión)",
                "requerido": True,
                "grupo": "Prescripción",
            },
            {
                "id": "pena_max_meses",
                "tipo": "numero",
                "etiqueta": "Pena máxima (meses de prisión)",
                "requerido": True,
                "grupo": "Prescripción",
            },
            {
                "id": "fecha_interrupcion",
                "tipo": "fecha",
                "etiqueta": "Última actuación que interrumpió la prescripción",
                "requerido": True,
                "ayuda": "Desde esta fecha corre el término medio aritmético.",
                "grupo": "Prescripción",
            },
            {
                "id": "actuacion_interrupcion",
                "tipo": "texto",
                "etiqueta": "¿Qué actuación fue?",
                "por_defecto": "la orden de aprehensión",
                "grupo": "Prescripción",
            },
            PERSONA_MP,
            {**PERSONA_VICTIMAS, "etiqueta": "Víctima (para notificar)"},
            *AUDIENCIA_OPCIONAL,
        ],
        "variantes": [
            {
                "clave": "con_calculo",
                "nombre": "Con cálculo de prescripción",
                "descripcion": "Desarrolla el término medio y la fecha en que operó.",
                "rubro": "ESCRITO DE LA DEFENSA; SOBRESEIMIENTO TOTAL",
                "plantilla": "{{>encabezado}}Por recibido, a las {{hora_recepcion|hora}} del día {{fecha_recepcion|letra}}, el escrito signado por "
                "{{defensor_lic}} {{defensor_nombre}}, {{defensor_calidad}} {{imputados_del}} {{imputados_nombres}}, relativo a la causa penal "
                "**{{causa}}**, seguida en su contra por el delito de **{{delito|mayus}}**{{#si victima_nombre}}, cometido en perjuicio de "
                "{{victima_nombre}}{{/si}}. En dicho escrito, con fundamento en {{fundamento_promovente}}, solicita que se decrete el "
                "sobreseimiento total de la presente causa penal por haber operado la prescripción.\n\n"
                "En consecuencia, se toma conocimiento de lo anterior y se ordena agregar el ocurso de cuenta a la carpeta administrativa "
                "correspondiente. Del registro electrónico de la causa se advierte que los hechos acontecieron el {{fecha_hechos|letra}}"
                "{{#si fecha_sustraccion}}; que el {{fecha_sustraccion|letra}} se declaró {{imputados_al}} sustraído de la acción de la justicia{{/si}}"
                "{{#si fecha_orden}}; y que el {{fecha_orden|letra}} se libró orden de aprehensión, la cual a la fecha no ha sido ejecutada{{/si}}.\n\n"
                "El delito que se atribuye se sanciona{{#si articulo_pena}} conforme al artículo {{articulo_pena}} del Código Penal del Estado{{/si}} "
                "con prisión de {{pena_min_texto}} a {{pena_max_texto}}, cuyo término medio aritmético es de {{termino_medio}}. Desde "
                "{{actuacion_interrupcion}}, del {{fecha_interrupcion|letra}}, dicho plazo ha transcurrido en exceso, por lo que operó la "
                "prescripción el {{fecha_prescripcion|letra}}, de conformidad con los artículos 105, 106 y 108 del Código Penal del Estado.\n\n"
                "Por tanto, al haberse extinguido la acción penal, con fundamento en los artículos 327, fracción VI, 328 y 329 del Código "
                "Nacional de Procedimientos Penales, se decreta el **SOBRESEIMIENTO TOTAL** de la presente causa penal en favor de "
                "{{imputados_nombres}}. Este sobreseimiento tiene efectos de sentencia absolutoria, pone fin al procedimiento, inhibe una nueva "
                "persecución penal por los mismos hechos y hace cesar las medidas cautelares que, en su caso, se hubieren impuesto."
                "{{#si fecha_orden}} Se deja sin efectos la orden de aprehensión librada el {{fecha_orden|letra}}; gírese oficio al Agente del "
                "Ministerio Público para su cancelación.{{/si}} Una vez que cause estado la presente determinación, archívese la carpeta "
                "administrativa como asunto totalmente concluido.\n\n{{>notificaciones}}{{>firma}}",
            },
            {
                "clave": "breve",
                "nombre": "Breve",
                "descripcion": "Decreta el sobreseimiento sin desarrollar el cálculo.",
                "rubro": "SOBRESEIMIENTO TOTAL",
                "plantilla": "{{>encabezado}}Por recibido el escrito de {{defensor_lic}} {{defensor_nombre}}, {{defensor_calidad}}, en la causa penal **{{causa}}**. "
                "Al haber transcurrido en exceso el término medio aritmético de la pena ({{termino_medio}}) desde el {{fecha_interrupcion|letra}}, "
                "operó la prescripción de la acción penal. Con fundamento en los artículos 327, fracción VI, 328 y 329 del Código Nacional de "
                "Procedimientos Penales, se decreta el **SOBRESEIMIENTO TOTAL** en favor de {{imputados_nombres}}, con efectos de sentencia "
                "absolutoria.{{#si fecha_orden}} Se deja sin efectos la orden de aprehensión del {{fecha_orden|letra}}.{{/si}}\n\n"
                "{{>notificaciones_breve}}{{>firma}}",
            },
            {
                "clave": "audiencia",
                "nombre": "Cita a audiencia (art. 327)",
                "descripcion": "No resuelve todavía: señala audiencia para debatir la solicitud.",
                "rubro": "ESCRITO DE LA DEFENSA; SE SEÑALA AUDIENCIA",
                "plantilla": "{{>encabezado}}Por recibido, a las {{hora_recepcion|hora}} del día {{fecha_recepcion|letra}}, el escrito signado por "
                "{{defensor_lic}} {{defensor_nombre}}, {{defensor_calidad}} {{imputados_del}} {{imputados_nombres}}, en la causa penal "
                "**{{causa}}**, mediante el cual solicita el sobreseimiento total por prescripción de la acción penal.\n\n"
                "Con fundamento en el artículo 327, último párrafo, del Código Nacional de Procedimientos Penales, se señalan las "
                "**{{audiencia_hora|hora}} del día {{audiencia_fecha|letra}}** para que tenga verificativo la audiencia en la que se "
                "resolverá la solicitud, citando a las partes para que comparezcan.\n\n{{>notificaciones}}{{>firma}}",
            },
        ],
    },
    {
        "clave": "remision_ija",
        "nombre": "Remisión al Instituto de Justicia Alternativa",
        "descripcion": "El MP pide formular imputación; por el tipo de delito se canaliza primero a un mecanismo alternativo.",
        "preguntas": [
            {
                "id": "oficio",
                "tipo": "texto",
                "etiqueta": "Número de oficio del MP",
                "requerido": True,
                "grupo": "Escrito u oficio",
            },
            *RECEPCION,
            {
                "id": "nuc",
                "tipo": "texto",
                "etiqueta": "Número único de caso (NUC)",
                "requerido": True,
                "grupo": "Escrito u oficio",
            },
            {**PERSONA_MP, "campos": ["nombre", "genero", "correo"], "requerido": True},
            {
                "id": "unidad_mp",
                "tipo": "texto",
                "etiqueta": "Unidad del MP",
                "por_defecto": "Unidad Especializada de Delitos contra la Integridad Física y Daños",
                "grupo": "Escrito u oficio",
            },
            PERSONA_IMPUTADOS,
            {"id": "delito", "tipo": "texto", "etiqueta": "Delito", "requerido": True, "grupo": "Hechos"},
            {
                "id": "articulo_delito",
                "tipo": "texto",
                "etiqueta": "Artículo del Código Penal del Estado",
                "ayuda": "Por ejemplo, 236, fracción II.",
                "grupo": "Hechos",
            },
            {
                "id": "fecha_hechos",
                "tipo": "fecha",
                "etiqueta": "Fecha de los hechos",
                "requerido": True,
                "grupo": "Hechos",
            },
            {"id": "hora_hechos", "tipo": "hora", "etiqueta": "Hora aproximada de los hechos", "grupo": "Hechos"},
            {"id": "lugar_hechos", "tipo": "texto", "etiqueta": "Lugar de los hechos", "grupo": "Hechos"},
            {
                "id": "descripcion_hechos",
                "tipo": "texto",
                "etiqueta": "Qué pasó, en una frase",
                "ayuda": "Por ejemplo, un hecho vial tipo choque entre dos vehículos.",
                "grupo": "Hechos",
            },
            {
                "id": "modalidad",
                "tipo": "select",
                "etiqueta": "Forma de comisión",
                "por_defecto": "imprudencial",
                "opciones": [
                    {"valor": "imprudencial", "etiqueta": "Imprudencial (art. 18, fr. II)"},
                    {"valor": "dolosa", "etiqueta": "Dolosa (art. 18, fr. I)"},
                ],
                "grupo": "Hechos",
            },
            PERSONA_VICTIMAS,
            PERSONA_ASESOR,
            {
                "id": "correo_ija",
                "tipo": "correo",
                "etiqueta": "Correo del Instituto de Justicia Alternativa",
                "notificar": "correo",
                "destinatario": "Instituto de Justicia Alternativa",
                "por_defecto": "ija@ejemplo.gob.mx",
                "grupo": "Notificaciones",
            },
            CORREO_DEFENSORIA,
            *AUDIENCIA_OPCIONAL,
        ],
        "variantes": [
            {
                "clave": "con_tesis",
                "nombre": "Con tesis",
                "descripcion": "Invoca las tesis sobre mecanismos alternativos como derecho humano.",
                "rubro": "FORMULACIÓN DE IMPUTACIÓN; SE REMITE AL INSTITUTO DE JUSTICIA ALTERNATIVA",
                "plantilla": "{{>encabezado}}Por recibido el día {{fecha_recepcion|letra}}, a las {{hora_recepcion|hora}}, el oficio **{{oficio}}**, signado por "
                "{{mp_lic}} {{mp_nombre}}, Agente del Ministerio Público adscrit{{#si mp.0.genero=f}}a{{/si}}{{#no mp.0.genero=f}}o{{/no}} a la "
                "{{unidad_mp}}, relativo al número único de caso **{{nuc}}**. Mediante dicho oficio, con fundamento en el artículo 310 del "
                "Código Nacional de Procedimientos Penales, solicita se señale fecha y hora para formular imputación a {{imputados_nombres}}, "
                "por el hecho que la ley señala como el delito de **{{delito|mayus}}**{{#si articulo_delito}}, previsto y sancionado en el "
                "artículo {{articulo_delito}} del Código Penal del Estado de Chihuahua{{/si}}{{#si victimas_nombres}}, cometido en perjuicio de "
                "{{victimas_nombres}}{{/si}}. Los hechos acontecieron el día {{fecha_hechos|letra}}{{#si hora_hechos}}, aproximadamente a las "
                "{{hora_hechos|hora}}{{/si}}{{#si lugar_hechos}}, en {{lugar_hechos}}{{/si}}{{#si descripcion_hechos}}, donde se suscitó "
                "{{descripcion_hechos}}{{/si}}. El ilícito se cometió de manera {{modalidad}}, al tenor del artículo 18, fracción "
                "{{#si modalidad=imprudencial}}II{{/si}}{{#no modalidad=imprudencial}}I{{/no}}, del Código Penal del Estado.\n\n"
                "En consecuencia, se ordena radicar la indagatoria en la causa **{{causa}}**. Agréguese el oficio de cuenta a la carpeta "
                "administrativa a fin de que surta los efectos legales a que haya lugar.\n\n"
                "Visto el contenido del oficio de cuenta y la calificación jurídica otorgada a los hechos, se determina **no señalar audiencia "
                "inicial** hasta en tanto se agote la posibilidad de celebrar un acuerdo, con el fin de **privilegiar la justicia restaurativa**, "
                "con fundamento en el tercer párrafo del artículo 17 de la Constitución Política de los Estados Unidos Mexicanos. Por lo que se "
                "ordena canalizar el presente asunto al Instituto de Justicia Alternativa del Poder Judicial del Estado, a fin de que verifique "
                "la viabilidad de llevar a cabo un mecanismo alternativo de solución de controversias.\n\n"
                "En la inteligencia de que éste es un procedimiento voluntario y las partes pueden apartarse de él en el momento que lo deseen "
                'para continuar con la secuela procesal. __Son aplicables las tesis con número de registro 2004630, de rubro: "ACCESO A LOS '
                "MECANISMOS ALTERNATIVOS DE SOLUCIÓN DE CONTROVERSIAS, COMO DERECHO HUMANO. GOZA DE LA MISMA DIGNIDAD QUE EL ACCESO A LA "
                'JURISDICCIÓN DEL ESTADO", y la diversa 2004377, de rubro: "ACUERDOS REPARATORIOS. LA OMISIÓN DEL JUEZ DE CONTROL DE CUMPLIR '
                "DESDE SU PRIMERA INTERVENCIÓN CON SU OBLIGACIÓN DE EXHORTAR A LAS PARTES A CELEBRARLOS Y EXPLICAR LOS EFECTOS Y MECANISMOS DE "
                "MEDIACIÓN Y CONCILIACIÓN DISPONIBLES, VIOLA DERECHOS HUMANOS CON TRASCENDENCIA AL FALLO RECURRIDO, QUE ORIGINA LA REPOSICIÓN DEL "
                'PROCEDIMIENTO (NUEVO SISTEMA DE JUSTICIA PENAL EN EL ESTADO DE MORELOS)".__\n\n{{>notificaciones}}{{>firma}}',
            },
            {
                "clave": "sin_tesis",
                "nombre": "Sin tesis",
                "descripcion": "Misma decisión, más corta y sin transcribir tesis.",
                "rubro": "FORMULACIÓN DE IMPUTACIÓN; SE REMITE AL INSTITUTO DE JUSTICIA ALTERNATIVA",
                "plantilla": "{{>encabezado}}Por recibido el oficio **{{oficio}}** de {{mp_lic}} {{mp_nombre}}, Agente del Ministerio Público, relativo al número "
                "único de caso **{{nuc}}**, por el que solicita audiencia para formular imputación a {{imputados_nombres}} por el delito de "
                "**{{delito|mayus}}**. Se radica en la causa **{{causa}}**.\n\n"
                "Atendiendo a la naturaleza del hecho, y con el fin de privilegiar la justicia restaurativa conforme al tercer párrafo del "
                "artículo 17 constitucional, no se señala audiencia inicial por ahora y se canaliza el asunto al Instituto de Justicia "
                "Alternativa del Poder Judicial del Estado para explorar un mecanismo alternativo de solución de controversias, que es "
                "voluntario para las partes.\n\n{{>notificaciones}}{{>firma}}",
            },
            {
                "clave": "con_audiencia",
                "nombre": "Señala audiencia inicial",
                "descripcion": "Alternativa: sí señala la audiencia de formulación de imputación.",
                "rubro": "FORMULACIÓN DE IMPUTACIÓN; SE SEÑALA AUDIENCIA",
                "plantilla": "{{>encabezado}}Por recibido el oficio **{{oficio}}** de {{mp_lic}} {{mp_nombre}}, Agente del Ministerio Público, relativo al número "
                "único de caso **{{nuc}}**. Se radica en la causa **{{causa}}** y, con fundamento en el artículo 310 del Código Nacional de "
                "Procedimientos Penales, se señalan las **{{audiencia_hora|hora}} del día {{audiencia_fecha|letra}}** para la audiencia inicial "
                "en la que se formulará imputación a {{imputados_nombres}} por el delito de **{{delito|mayus}}**. Cítese {{imputados_al}} con el "
                "apercibimiento de ley, haciéndole saber su derecho a comparecer con defensor; de no contar con uno, se le designará "
                "defensor público.\n\n{{>notificaciones}}{{>firma}}",
            },
        ],
    },
    {
        "clave": "revocacion_defensor",
        "nombre": "Revocación de defensor particular",
        "descripcion": "El imputado revoca a su defensor particular y pide que se le asigne uno público.",
        "preguntas": [
            *RECEPCION,
            PERSONA_IMPUTADOS,
            {
                "id": "defensor_revocado",
                "tipo": "personas",
                "etiqueta": "Defensor particular revocado",
                "campos": ["nombre", "genero", "correo"],
                "calidad": {"m": "defensor particular", "f": "defensora particular"},
                "notificar": "correo",
                "requerido": True,
                "grupo": "Partes",
            },
            {
                "id": "motivo",
                "tipo": "select",
                "etiqueta": "Motivo que expresa",
                "por_defecto": "economico",
                "opciones": [
                    {"valor": "economico", "etiqueta": "No puede pagar defensor particular"},
                    {"valor": "ninguno", "etiqueta": "No expresa motivo"},
                ],
                "grupo": "Escrito u oficio",
            },
            {
                "id": "audiencia_pendiente",
                "tipo": "sino",
                "etiqueta": "¿Hay una audiencia ya señalada?",
                "grupo": "Causa",
            },
            {
                "id": "audiencia_tipo",
                "tipo": "texto",
                "etiqueta": "Tipo de audiencia",
                "mostrar_si": {"id": "audiencia_pendiente", "valor": True},
                "grupo": "Causa",
            },
            {
                "id": "audiencia_fecha",
                "tipo": "fecha",
                "etiqueta": "Fecha de la audiencia",
                "mostrar_si": {"id": "audiencia_pendiente", "valor": True},
                "grupo": "Causa",
            },
            {
                "id": "audiencia_hora",
                "tipo": "hora",
                "etiqueta": "Hora de la audiencia",
                "mostrar_si": {"id": "audiencia_pendiente", "valor": True},
                "grupo": "Causa",
            },
            PERSONA_MP,
            CORREO_DEFENSORIA,
        ],
        "variantes": [
            {
                "clave": "estandar",
                "nombre": "Estándar",
                "descripcion": "Tiene por revocado al defensor y gira oficio a la Defensoría.",
                "rubro": "REVOCACIÓN DE DEFENSOR; SE SOLICITA DEFENSOR PÚBLICO",
                "plantilla": "{{>encabezado}}Por recibido, a las {{hora_recepcion|hora}} del día {{fecha_recepcion|letra}}, el escrito signado por "
                "{{imputados_el}} {{imputados_nombres}}, dentro de la causa penal **{{causa}}**, mediante el cual revoca{{#si imputados_plural}}n{{/si}} "
                "el nombramiento de {{defensor_revocado_lic}} {{defensor_revocado_nombre}} como su {{defensor_revocado_calidad}}"
                "{{#si motivo=economico}}, y solicita{{#si imputados_plural}}n{{/si}} se le{{#si imputados_plural}}s{{/si}} designe defensor público "
                "por no contar con recursos económicos para cubrir los honorarios de uno particular{{/si}}{{#no motivo=economico}}, y solicita"
                "{{#si imputados_plural}}n{{/si}} se le{{#si imputados_plural}}s{{/si}} designe defensor público{{/no}}.\n\n"
                "Con fundamento en los artículos 17, 115, 121 y 122 del Código Nacional de Procedimientos Penales, se tiene por revocado el "
                "nombramiento de {{defensor_revocado_lic}} {{defensor_revocado_nombre}}. A fin de no dejar en estado de indefensión "
                "{{imputados_al}}, gírese oficio al Instituto de Defensoría Pública Penal para que designe a quien asumirá la defensa técnica "
                "e informe a este Juzgado a la brevedad.{{#si audiencia_pendiente}} Lo anterior, considerando que se encuentra señalada la "
                "audiencia de {{audiencia_tipo}} para las **{{audiencia_hora|hora}} del día {{audiencia_fecha|letra}}**.{{/si}}\n\n"
                "{{>notificaciones}}{{>firma}}",
            },
            {
                "clave": "breve",
                "nombre": "Breve",
                "descripcion": "Un párrafo y notificación compacta.",
                "rubro": "REVOCACIÓN DE DEFENSOR",
                "plantilla": "{{>encabezado}}Por recibido el escrito de {{imputados_nombres}} en la causa **{{causa}}**. Con fundamento en los artículos 17, 121 y "
                "122 del Código Nacional de Procedimientos Penales, se tiene por revocado a {{defensor_revocado_lic}} {{defensor_revocado_nombre}} "
                "y se solicita a la Defensoría Pública Penal la designación de defensor público.\n\n{{>notificaciones_breve}}{{>firma}}",
            },
        ],
    },
    {
        "clave": "renuncia_defensa",
        "nombre": "Renuncia de defensa con plazo",
        "descripcion": "El defensor particular renuncia; se da plazo para nombrar otro con apercibimiento.",
        "preguntas": [
            *RECEPCION,
            {
                "id": "defensor_renuncia",
                "tipo": "personas",
                "etiqueta": "Defensor que renuncia",
                "campos": ["nombre", "genero", "correo"],
                "calidad": {"m": "defensor particular", "f": "defensora particular"},
                "notificar": "correo",
                "requerido": True,
                "grupo": "Partes",
            },
            PERSONA_IMPUTADOS,
            {"id": "delito", "tipo": "texto", "etiqueta": "Delito", "grupo": "Causa"},
            {
                "id": "plazo_dias",
                "tipo": "numero",
                "etiqueta": "Días para nombrar nuevo defensor",
                "por_defecto": "3",
                "grupo": "Causa",
            },
            {
                "id": "audiencia_pendiente",
                "tipo": "sino",
                "etiqueta": "¿Hay una audiencia ya señalada?",
                "grupo": "Causa",
            },
            {
                "id": "audiencia_tipo",
                "tipo": "texto",
                "etiqueta": "Tipo de audiencia",
                "mostrar_si": {"id": "audiencia_pendiente", "valor": True},
                "grupo": "Causa",
            },
            {
                "id": "audiencia_fecha",
                "tipo": "fecha",
                "etiqueta": "Fecha de la audiencia",
                "mostrar_si": {"id": "audiencia_pendiente", "valor": True},
                "grupo": "Causa",
            },
            {
                "id": "audiencia_hora",
                "tipo": "hora",
                "etiqueta": "Hora de la audiencia",
                "mostrar_si": {"id": "audiencia_pendiente", "valor": True},
                "grupo": "Causa",
            },
            PERSONA_MP,
        ],
        "variantes": [
            {
                "clave": "estandar",
                "nombre": "Estándar",
                "descripcion": "Plazo, apercibimiento de defensor público y aviso de la audiencia.",
                "rubro": "RENUNCIA DE DEFENSA",
                "plantilla": "{{>encabezado}}Por recibido, a las {{hora_recepcion|hora}} del día {{fecha_recepcion|letra}}, el escrito signado por "
                "{{defensor_renuncia_lic}} {{defensor_renuncia_nombre}}, mediante el cual renuncia a la defensa {{imputados_del}} "
                "{{imputados_cc}} {{imputados_nombres}}, dentro de la causa penal **{{causa}}**{{#si delito}}, por el delito de "
                "**{{delito|mayus}}**{{/si}}.\n\n"
                "Con fundamento en los artículos 17 y 121 del Código Nacional de Procedimientos Penales, se tiene por presentada la renuncia; "
                "sin embargo, {{defensor_renuncia_lic}} {{defensor_renuncia_nombre}} continuará con la defensa hasta en tanto "
                "{{imputados_el}} nombre{{#si imputados_plural}}n{{/si}} a quien deba sustituirle. Se concede a {{imputados_el}} un plazo de "
                "**{{plazo_dias|letra}} días hábiles** para designar nuevo defensor particular, con el apercibimiento de que, de no hacerlo, se "
                "le{{#si imputados_plural}}s{{/si}} designará un defensor público.{{#si audiencia_pendiente}} Se hace del conocimiento de las "
                "partes que continúan señaladas las **{{audiencia_hora|hora}} del día {{audiencia_fecha|letra}}** para la audiencia de "
                "{{audiencia_tipo}}.{{/si}}\n\n{{>notificaciones}}{{>firma}}",
            },
            {
                "clave": "breve",
                "nombre": "Breve",
                "descripcion": "Un párrafo con el plazo y el apercibimiento.",
                "rubro": "RENUNCIA DE DEFENSA",
                "plantilla": "{{>encabezado}}Se tiene por presentada la renuncia de {{defensor_renuncia_lic}} {{defensor_renuncia_nombre}} a la defensa de "
                "{{imputados_nombres}} en la causa **{{causa}}**. Se concede un plazo de {{plazo_dias|letra}} días hábiles para nombrar nuevo "
                "defensor, apercibiendo que de no hacerlo se designará defensor público, con fundamento en los artículos 17 y 121 del Código "
                "Nacional de Procedimientos Penales.\n\n{{>notificaciones_breve}}{{>firma}}",
            },
        ],
    },
    {
        "clave": "contestacion_ispj",
        "nombre": "Contestación de oficio de Servicios Previos al Juicio",
        "descripcion": "Servicios Previos al Juicio pregunta si siguen vigentes las obligaciones del imputado.",
        "preguntas": [
            {
                "id": "oficio",
                "tipo": "texto",
                "etiqueta": "Número de oficio",
                "requerido": True,
                "grupo": "Escrito u oficio",
            },
            *RECEPCION,
            {
                "id": "firmante_oficio",
                "tipo": "personas",
                "etiqueta": "Quién firma el oficio",
                "campos": ["nombre", "genero"],
                "calidad": {"m": "supervisor", "f": "supervisora"},
                "grupo": "Escrito u oficio",
            },
            PERSONA_IMPUTADOS,
            {
                "id": "vigentes",
                "tipo": "sino",
                "etiqueta": "¿Siguen vigentes las obligaciones (medidas cautelares)?",
                "grupo": "Respuesta",
            },
            {
                "id": "resolucion",
                "tipo": "texto",
                "etiqueta": "Resolución que las hizo cesar",
                "por_defecto": "el sobreseimiento total",
                "mostrar_si": {"id": "vigentes", "valor": False},
                "grupo": "Respuesta",
            },
            {
                "id": "fecha_resolucion",
                "tipo": "fecha",
                "etiqueta": "Fecha de esa resolución",
                "mostrar_si": {"id": "vigentes", "valor": False},
                "grupo": "Respuesta",
            },
            {
                "id": "correo_ispj",
                "tipo": "correo",
                "etiqueta": "Correo de Servicios Previos al Juicio",
                "notificar": "correo",
                "destinatario": "Instituto de Servicios Previos al Juicio",
                "por_defecto": "serviciosprevios@ejemplo.gob.mx",
                "grupo": "Notificaciones",
            },
        ],
        "variantes": [
            {
                "clave": "estandar",
                "nombre": "Estándar",
                "descripcion": "Contesta de forma expresa si las obligaciones siguen vigentes.",
                "rubro": "OFICIO DEL INSTITUTO DE SERVICIOS PREVIOS AL JUICIO",
                "plantilla": "{{>encabezado}}Por recibido, a las {{hora_recepcion|hora}} del día {{fecha_recepcion|letra}}, el oficio **{{oficio}}**, signado por "
                "{{firmante_oficio_lic}} {{firmante_oficio_nombre}}, del Instituto de Servicios Previos al Juicio, mediante el cual solicita "
                "se le informe si continúan vigentes las obligaciones impuestas {{imputados_al}} {{imputados_nombres}}, dentro de la causa penal "
                "**{{causa}}**.\n\n"
                "{{#si vigentes}}Del registro electrónico de la causa se advierte que las medidas cautelares impuestas continúan vigentes, por "
                "lo que deberá continuar con su supervisión en los términos ordenados.{{/si}}"
                "{{#no vigentes}}Del registro electrónico de la causa se advierte que el {{fecha_resolucion|letra}} se decretó "
                "{{resolucion}}, por lo que las obligaciones impuestas {{imputados_al}} **ya no se encuentran vigentes** y debe cesar su "
                "supervisión, de conformidad con los artículos 327 y 328 del Código Nacional de Procedimientos Penales.{{/no}}\n\n"
                "{{>notificaciones}}{{>firma}}",
            },
            {
                "clave": "breve",
                "nombre": "Breve",
                "descripcion": "Respuesta en un párrafo.",
                "rubro": "SE CONTESTA OFICIO",
                "plantilla": "{{>encabezado}}En atención al oficio **{{oficio}}** del Instituto de Servicios Previos al Juicio, relativo a {{imputados_nombres}} en la "
                "causa **{{causa}}**, se informa que las obligaciones impuestas {{#si vigentes}}continúan vigentes{{/si}}{{#no vigentes}}ya no están "
                "vigentes, en virtud de {{resolucion}} decretado el {{fecha_resolucion|letra}}{{/no}}.\n\n{{>notificaciones_breve}}{{>firma}}",
            },
        ],
    },
]


PERSONA_ACUSADOS = {
    **PERSONA_IMPUTADOS,
    "etiqueta": "Acusados",
    "calidad": {"m": "acusado", "f": "acusada", "mp": "acusados", "fp": "acusadas"},
}
DOMICILIO_TRIBUNAL = (
    "en el Centro de Justicia, ubicado en calle Melchor Ocampo, número 119 (ciento diecinueve), de la colonia Barrio de San Pedro, "
    "de esta ciudad"
)
ESTRADOS_BREVE = (
    "__En la inteligencia de que, si el oficial notificador advierte que alguno de los domicilios señalados está deshabitado o tiene "
    "información en cuanto a que se realizó algún cambio de domicilio, deberá realizar la notificación correspondiente a través de los "
    "**estrados** con los que cuenta este Tribunal de Control, en términos de lo dispuesto por los artículos 82, fracción II, y 85 del "
    "Código Nacional de Procedimientos Penales.__\n\n"
)
DERECHOS_VICTIMA_ACUSACION = (
    "En el entendido de que la Representación Social deberá hacerle de su conocimiento que, dentro de los tres días siguientes a su notificación, "
    "podrá, en términos de los artículos 337 y 338 del Código Nacional de Procedimientos Penales, mediante escrito: **a.** Constituirse como acusador "
    "coadyuvante; **b.** Señalar los vicios formales de la acusación y requerir su corrección; **c.** Ofrecer los medios de prueba que estime necesarios "
    "para complementar la acusación del Ministerio Público; **d.** Solicitar el pago de la reparación del daño y cuantificar su monto; **e.** Descubrir "
    "los medios de prueba que pretenda ofrecer en la audiencia del juicio (entrega de copia de los registros correspondientes). También se le debe "
    "comunicar que su inasistencia injustificada a la audiencia intermedia no la suspende, y que la misma puede llevarse a cabo; **f.** Que en la "
    "referida audiencia podrá celebrarse una forma de terminación anticipada del proceso consistente en el procedimiento abreviado, en el que se dicta "
    "una sentencia en la cual se define la pena a imponer y el daño a reparar; el Ministerio Público podrá solicitar la reducción de hasta un tercio o "
    "una mitad de la pena mínima aplicable y el acusado podría ser acreedor a beneficios preliberacionales o de sustitución de sanciones; en este caso, "
    "si tiene una oposición debe acudir a hacerla valer en audiencia, ya que su inasistencia no es motivo para que no se autorice; **g.** De no "
    "autorizarse ninguno de los anteriores, se determinará qué pruebas deben desahogarse para la preparación del juicio oral, dictándose el "
    "correspondiente auto de apertura a juicio oral."
)
DERECHOS_ACUSADO = (
    "Con el apercibimiento de que deberá{{#si imputados_plural}}n{{/si}} presentarse acompañad{{#si imputados.0.genero=f}}a{{/si}}{{#no imputados.0.genero=f}}o{{/no}}"
    "{{#si imputados_plural}}s{{/si}} de su abogado defensor particular, ya que en caso contrario este Tribunal le{{#si imputados_plural}}s{{/si}} "
    "designará un Defensor Penal Público que l{{#si imputados_plural}}os{{/si}}{{#no imputados_plural}}o{{/no}} asistirá gratuitamente, y que de no comparecer "
    "sin causa justificada a la audiencia indicada (habiendo sido debidamente citados y legalmente notificados) se podrá ordenar su comparecencia por "
    "medio de la fuerza pública y posteriormente su aprehensión, en términos de lo que establecen los artículos 20, apartado B, fracción VIII, de la "
    "Constitución Federal y 82, 83, 92, 115, 121, 122, 141 y 310 del Código Nacional de Procedimientos Penales; asimismo, informándoseles que dentro de "
    "los diez días contados a partir de que fenezca el plazo, ellos o su defensor, mediante escrito dirigido al Juez de Control, podrán: **a.** Señalar "
    "vicios formales del escrito de acusación —no obstante, tendrán la misma oportunidad en la audiencia intermedia—; **b.** Ofrecer los medios de prueba "
    "que pretendan se desahoguen en el juicio; **c.** Solicitar la acumulación o separación de acusaciones; **d.** Manifestarse sobre los acuerdos "
    "probatorios; y **e.** Descubrir los medios de prueba que pretendan ofrecer en el juicio (debiendo entregar copias de los registros correspondientes). "
    "Lo anterior en términos de los numerales 82 y 83 del Código Nacional de Procedimientos Penales."
)
MULTA_UMA = (
    "Con el apercibimiento de que, de no acudir sin justa causa, se le podrá imponer una multa de veinte unidades de medida y actualización, de "
    "conformidad con los artículos 57, 83 y 104, fracción II, del Código Nacional de Procedimientos Penales."
)

MACHOTES += [
    {
        "clave": "formulacion_acusacion",
        "nombre": "Formulación de la acusación (se fija fecha)",
        "descripcion": "El MP presenta su escrito de acusación: se tiene por presentada y se señala la audiencia intermedia.",
        "preguntas": [
            *RECEPCION,
            {"id": "oficio", "tipo": "texto", "etiqueta": "Número de oficio del MP", "grupo": "Escrito u oficio"},
            {"id": "nuc", "tipo": "texto", "etiqueta": "Número único de caso (NUC)", "grupo": "Escrito u oficio"},
            {**PERSONA_MP, "requerido": True},
            {
                "id": "unidad_mp",
                "tipo": "texto",
                "etiqueta": "Unidad del MP",
                "ayuda": "Por ejemplo, Unidad Especializada en Delitos de Robo.",
                "grupo": "Escrito u oficio",
            },
            {
                "id": "fojas",
                "tipo": "numero",
                "etiqueta": "Fojas del escrito de acusación",
                "requerido": True,
                "grupo": "Escrito u oficio",
            },
            {
                "id": "copias_traslado",
                "tipo": "numero",
                "etiqueta": "Copias de traslado",
                "ayuda": "Déjalo vacío si no se indican.",
                "grupo": "Escrito u oficio",
            },
            PERSONA_ACUSADOS,
            {"id": "delito", "tipo": "texto", "etiqueta": "Delito", "requerido": True, "grupo": "Causa"},
            {
                "id": "articulo_delito",
                "tipo": "texto",
                "etiqueta": "Artículo del Código Penal del Estado",
                "grupo": "Causa",
            },
            {
                "id": "victima_nombre",
                "tipo": "texto",
                "etiqueta": "En perjuicio de",
                "ayuda": "Nombre de la víctima, o «la Sociedad».",
                "grupo": "Causa",
            },
            {
                "id": "audiencia_fecha",
                "tipo": "fecha",
                "etiqueta": "Fecha de la audiencia intermedia",
                "requerido": True,
                "grupo": "Audiencia",
            },
            {
                "id": "audiencia_hora",
                "tipo": "hora",
                "etiqueta": "Hora de la audiencia intermedia",
                "requerido": True,
                "grupo": "Audiencia",
            },
            {
                "id": "tiene_defensor",
                "tipo": "sino",
                "etiqueta": "¿Los acusados ya tienen defensor?",
                "por_defecto": True,
                "grupo": "Partes",
            },
            {
                **PERSONA_DEFENSOR,
                "etiqueta": "Defensor",
                "mostrar_si": {"id": "tiene_defensor", "valor": True},
                "calidad": {"m": "Defensor", "f": "Defensora"},
            },
            {**PERSONA_VICTIMAS, "etiqueta": "Víctima o su representante (para notificar)"},
            {**PERSONA_ASESOR, "notificar": "correo", "campos": ["nombre", "genero", "correo"]},
            {**CORREO_DEFENSORIA, "mostrar_si": {"id": "tiene_defensor", "valor": False}},
        ],
        "variantes": [
            {
                "clave": "estandar",
                "nombre": "Estándar",
                "descripcion": "Con los derechos de la víctima y de los acusados, apercibimientos y traslado.",
                "rubro": "FORMULACIÓN DE LA ACUSACIÓN (SE FIJA FECHA)",
                "plantilla": "{{>encabezado}}Por recibido a las {{hora_recepcion|hora}} del día {{fecha_recepcion|letra}}, y turnado a este juzgador para su "
                "acuerdo y firma, el escrito{{#si oficio}} número **{{oficio}}**{{/si}}, signado por {{mp_lic}} {{mp_nombre}}, Agente del "
                "Ministerio Público{{#si unidad_mp}} adscrit{{#si mp.0.genero=f}}a{{/si}}{{#no mp.0.genero=f}}o{{/no}} a la {{unidad_mp}}{{/si}}"
                "{{#si nuc}}, con número único de caso {{nuc}}{{/si}}, relativo a la causa penal número **{{causa}}**, la cual se instruye en "
                "contra de {{imputados_nombres}}, por hechos que la ley señala como delito de **{{delito|mayus}}**{{#si articulo_delito}}, "
                "previsto y sancionado sin prejuzgar en el artículo {{articulo_delito}} del Código Penal del Estado{{/si}}{{#si victima_nombre}}, "
                "cometido en perjuicio de **{{victima_nombre|mayus}}**{{/si}}; mediante el cual, con fundamento en los artículos 323, 324, "
                "fracción III, 334 y 335 del Código Nacional de Procedimientos Penales, formula acusación y solicita se fije fecha y hora para "
                "llevar a cabo audiencia intermedia.\n\n"
                "Por lo que, de conformidad con lo establecido en el numeral 323 y demás aplicables del Código Nacional de Procedimientos "
                "Penales, se tiene por presentada la acusación, constante de {{fojas|cifra}} fojas{{#si copias_traslado}}, con original y "
                "{{copias_traslado|cifra}} copias de traslado{{/si}}. Por otra parte, de conformidad con lo que disponen los numerales 52 y 341 "
                "del ordenamiento legal en cita, se señalan las **{{audiencia_hora|hora|mayus}} DEL {{audiencia_fecha|letra|mayus}}** a efecto "
                "de que tenga verificativo la audiencia intermedia, que se llevará a cabo en alguna de las salas de audiencia de este Juzgado "
                "de Control, " + DOMICILIO_TRIBUNAL + ".\n\n"
                "{{#no tiene_defensor}}Toda vez que de autos no se advierte que {{imputados_el}} {{imputados_nombres}} cuente"
                "{{#si imputados_plural}}n{{/si}} con defensor designado, requiérase a la **Defensoría Pública Penal** para que designe un "
                "Defensor Penal Público{{#si imputados_plural}} a cada uno de ellos{{/si}}, quien deberá comparecer a la audiencia intermedia "
                "señalada en el presente proveído y asumir la defensa técnica; con el apercibimiento de que, de no hacerlo sin justa causa, se "
                "le podrá imponer una multa de veinte unidades de medida y actualización, de conformidad con los artículos 20, apartado B, "
                "fracción VIII, de la Constitución Federal y 17, 57, 104, fracción II, y 121 del Código Nacional de Procedimientos Penales.\n\n{{/no}}"
                "**NOTIFÍQUESE.-** Vía correo electrónico autorizado, {{#cada notif_correo}}{{texto_min}}{{#no ultimo}}; {{/no}}{{/cada}} "
                "(__anexándoles copia escaneada del escrito de acusación__). " + MULTA_UMA + "\n\n"
                "{{#si victimas_n}}{{victimas_al|capital}} {{victimas_nombres}}{{#cada victimas}}{{#si telefono}}, al número telefónico {{telefono}}"
                "{{/si}}{{#si domicilio}}, y en caso de no ser posible por dicho medio, en el domicilio ubicado en {{domicilio}}{{/si}}{{/cada}}. "
                + DERECHOS_VICTIMA_ACUSACION
                + "\n\n{{/si}}"
                "En cuanto a {{imputados_el}}, {{#cada imputados}}**{{NOMBRE}}**{{#si domicilio}}, de manera personal en el domicilio ubicado en "
                "{{domicilio}}{{/si}}{{#si telefono}}, y de no ser posible por tal medio, vía telefónica al número {{telefono}}{{/si}}"
                "{{#no ultimo}}; {{/no}}{{/cada}}. " + DERECHOS_ACUSADO + "\n\n"
                "Finalmente, se le{{#si imputados_plural}}s{{/si}} debe entregar una __copia del escrito de acusación__ a {{imputados_el}}, e "
                "informarle{{#si imputados_plural}}s{{/si}} que los antecedentes recabados durante la investigación quedan a su disposición en la "
                "unidad de investigación aludida.\n\n" + ESTRADOS_BREVE + "{{>firma}}",
            },
            {
                "clave": "breve",
                "nombre": "Breve",
                "descripcion": "Tiene por presentada la acusación y fija la audiencia, sin transcribir derechos.",
                "rubro": "FORMULACIÓN DE LA ACUSACIÓN (SE FIJA FECHA)",
                "plantilla": "{{>encabezado}}Por recibido el escrito de acusación de {{mp_lic}} {{mp_nombre}}, Agente del Ministerio Público, en la causa "
                "penal **{{causa}}**, en contra de {{imputados_nombres}}, por el delito de **{{delito|mayus}}**. Con fundamento en los artículos "
                "323, 324, fracción III, 334 y 335 del Código Nacional de Procedimientos Penales, se tiene por presentada la acusación, constante "
                "de {{fojas|cifra}} fojas, y con fundamento en los numerales 52 y 341 del mismo ordenamiento, se señalan las "
                "**{{audiencia_hora|hora|mayus}} DEL {{audiencia_fecha|letra|mayus}}** para la audiencia intermedia, "
                + DOMICILIO_TRIBUNAL
                + ". "
                "Córrase traslado a las partes con copia del escrito de acusación, en términos del artículo 336 del citado Código.\n\n"
                "{{>notificaciones}}{{>firma}}",
            },
        ],
    },
    {
        "clave": "audiencia_inicial_ija",
        "nombre": "Audiencia inicial (el IJA no logró acuerdo)",
        "descripcion": "El Instituto de Justicia Alternativa informa que se concluyó sin acuerdo: se señala la audiencia inicial.",
        "preguntas": [
            *RECEPCION,
            {
                "id": "oficio",
                "tipo": "texto",
                "etiqueta": "Número de oficio del IJA",
                "requerido": True,
                "grupo": "Escrito u oficio",
            },
            {
                "id": "facilitador",
                "tipo": "personas",
                "etiqueta": "Facilitador del IJA",
                "campos": ["nombre", "genero"],
                "calidad": {"m": "Facilitador", "f": "Facilitadora"},
                "grupo": "Escrito u oficio",
            },
            {
                "id": "motivo_conclusion",
                "tipo": "select",
                "etiqueta": "Por qué se concluyó",
                "por_defecto": "voluntad",
                "opciones": [
                    {"valor": "voluntad", "etiqueta": "Una parte quiso seguir el proceso ante el juez"},
                    {"valor": "inasistencia", "etiqueta": "Las partes no acudieron"},
                ],
                "grupo": "Escrito u oficio",
            },
            PERSONA_IMPUTADOS,
            {"id": "delito", "tipo": "texto", "etiqueta": "Delito", "requerido": True, "grupo": "Causa"},
            {
                "id": "articulo_delito",
                "tipo": "texto",
                "etiqueta": "Artículo del Código Penal del Estado",
                "grupo": "Causa",
            },
            {"id": "victima_nombre", "tipo": "texto", "etiqueta": "En perjuicio de", "grupo": "Causa"},
            {
                "id": "audiencia_fecha",
                "tipo": "fecha",
                "etiqueta": "Fecha de la audiencia inicial",
                "requerido": True,
                "grupo": "Audiencia",
            },
            {
                "id": "audiencia_hora",
                "tipo": "hora",
                "etiqueta": "Hora de la audiencia inicial",
                "requerido": True,
                "grupo": "Audiencia",
            },
            {**PERSONA_MP, "requerido": True},
            {
                "id": "correo_ija",
                "tipo": "correo",
                "etiqueta": "Correo del Instituto de Justicia Alternativa",
                "notificar": "correo",
                "destinatario": "Instituto de Justicia Alternativa",
                "por_defecto": "ija@ejemplo.gob.mx",
                "grupo": "Notificaciones",
            },
            {
                "id": "pedir_defensor",
                "tipo": "sino",
                "etiqueta": "¿Se pide defensor público para el imputado?",
                "por_defecto": True,
                "grupo": "Notificaciones",
            },
            {**CORREO_DEFENSORIA, "notificar": None, "mostrar_si": {"id": "pedir_defensor", "valor": True}},
            PERSONA_VICTIMAS,
            PERSONA_ASESOR,
        ],
        "variantes": [
            {
                "clave": "estandar",
                "nombre": "Estándar",
                "descripcion": "Por informado el IJA, se señala audiencia y se pide defensor con apercibimiento.",
                "rubro": "SE RECIBE OFICIO DIVERSO",
                "plantilla": "{{>encabezado}}Por recibido a las {{hora_recepcion|hora}} del día {{fecha_recepcion|letra}}, el oficio **{{oficio}}**, signado "
                "por {{facilitador_lic}} {{facilitador_nombre}}, {{facilitador_calidad}} del Instituto de Justicia Alternativa del Poder Judicial "
                "del Estado, relativo a la causa penal **{{causa}}**, que se instruye en contra de {{imputados_nombres}}, por hechos señalados "
                "como el delito de **{{delito|mayus}}**{{#si articulo_delito}}, previsto y sancionado sin prejuzgar por el artículo "
                "{{articulo_delito}} del Código Penal del Estado{{/si}}{{#si victima_nombre}}, en perjuicio de {{victima_nombre}}{{/si}}; "
                "mediante el cual informa que {{#si motivo_conclusion=voluntad}}una de las partes manifestó su deseo de continuar el proceso en "
                "audiencia frente al juez, por lo que, atendiendo al principio de voluntariedad, se determinó concluir el asunto por falta de "
                "disposición de los usuarios{{/si}}{{#no motivo_conclusion=voluntad}}las partes no acudieron a las sesiones programadas, por lo "
                "que se determinó concluir el asunto{{/no}}.\n\n"
                "Visto lo anterior, se tiene por informado al Instituto y se ordena agregar el oficio de cuenta a la carpeta administrativa "
                "correspondiente; y con fundamento en los artículos 307, 310 y 311 del Código Nacional de Procedimientos Penales, se señalan las "
                "**{{audiencia_hora|hora|mayus}} DEL {{audiencia_fecha|letra|mayus}}** para que dé inicio la audiencia inicial, en las salas de "
                "estos Juzgados de Control, "
                + DOMICILIO_TRIBUNAL
                + ", solicitando la presencia de los intervinientes quince minutos antes de "
                "la hora señalada.\n\n"
                "**NOTIFÍQUESE.-** Vía correo electrónico autorizado para tal efecto, {{#cada notif_correo}}{{texto_min}}{{#no ultimo}}; {{/no}}"
                "{{/cada}}. En los términos de los artículos 82, fracción I, inciso b), y 83 del Código Nacional de Procedimientos Penales.\n\n"
                "{{#si pedir_defensor}}Comuníquese a la Coordinación de la **Defensoría Pública Penal**{{#si correo_defensoria}}, al correo "
                "electrónico [{{correo_defensoria}}]{{/si}}, a fin de que se sirva designar un Defensor Público Penal para que asista "
                "{{imputados_al}}, toda vez que no se advierte que cuente{{#si imputados_plural}}n{{/si}} con defensor; **apercibida** de que, en "
                "caso de no hacerlo sin causa justificada, se le impondrá una multa de veinte veces el valor diario de la Unidad de Medida y "
                "Actualización, en términos del artículo 104, fracción II, del Código Nacional de Procedimientos Penales. Lo anterior con "
                "fundamento en los artículos 20, apartados B y C, fracción VIII, de la Constitución Federal, 82, fracción I, inciso a), 83, 109, "
                "110, 113, fracción IV, 115, 141, fracción II, y 174 del ordenamiento procesal invocado.\n\n{{/si}}"
                "{{#cada notif_personal}}{{texto}}\n\n{{/cada}}"
                "Se apercibe {{imputados_al}} de que deberá{{#si imputados_plural}}n{{/si}} comparecer asistid{{#si imputados.0.genero=f}}a{{/si}}"
                "{{#no imputados.0.genero=f}}o{{/no}}{{#si imputados_plural}}s{{/si}} de defensor; de no contar con uno, se le"
                "{{#si imputados_plural}}s{{/si}} designará un Defensor Público Penal.\n\n"
                "Se les hace saber a los licenciados en Derecho que comparezcan a la audiencia en comento, tanto defensores como asesores "
                "jurídicos, que deben presentar su cédula profesional, en términos de los artículos 110 y 116 del Código Nacional de "
                "Procedimientos Penales.\n\n"
                + ESTRADOS_BREVE
                + "Notificaciones que deberán realizarse de conformidad con lo dispuesto por los numerales 82 al 87 del Código Nacional de "
                "Procedimientos Penales.\n\n{{>firma}}",
            },
            {
                "clave": "breve",
                "nombre": "Breve",
                "descripcion": "Por informado y se señala la audiencia, con notificaciones numeradas.",
                "rubro": "SE RECIBE OFICIO DIVERSO",
                "plantilla": "{{>encabezado}}Por recibido el oficio **{{oficio}}** del Instituto de Justicia Alternativa, por el que informa que concluyó sin "
                "acuerdo el mecanismo alternativo en la causa penal **{{causa}}**. Por informado; con fundamento en los artículos 307, 310 y 311 "
                "del Código Nacional de Procedimientos Penales, se señalan las **{{audiencia_hora|hora|mayus}} DEL "
                "{{audiencia_fecha|letra|mayus}}** para que dé inicio la audiencia inicial respecto de {{imputados_nombres}}, "
                + DOMICILIO_TRIBUNAL
                + ".\n\n{{>notificaciones}}{{>firma}}",
            },
        ],
    },
    {
        "clave": "sobreseimiento_mp",
        "nombre": "Sobreseimiento informado por el MP (art. 258)",
        "descripcion": "El MP informa una determinación (prescripción u otra) que no fue impugnada en los diez días: se decreta el sobreseimiento sin audiencia.",
        "preguntas": [
            *RECEPCION,
            {
                "id": "oficio",
                "tipo": "texto",
                "etiqueta": "Número de oficio del MP",
                "requerido": True,
                "grupo": "Escrito u oficio",
            },
            {**PERSONA_MP, "requerido": True},
            {
                "id": "determinacion",
                "tipo": "texto",
                "etiqueta": "Qué determinó el MP",
                "por_defecto": "la extinción de la acción penal por prescripción",
                "grupo": "Escrito u oficio",
            },
            {
                "id": "fecha_determinacion",
                "tipo": "fecha",
                "etiqueta": "Fecha de la determinación",
                "grupo": "Escrito u oficio",
            },
            {
                "id": "fecha_notificacion_victima",
                "tipo": "fecha",
                "etiqueta": "Fecha en que se notificó a la víctima",
                "grupo": "Escrito u oficio",
            },
            PERSONA_IMPUTADOS,
            {"id": "delito", "tipo": "texto", "etiqueta": "Delito", "requerido": True, "grupo": "Causa"},
            {
                "id": "fecha_orden",
                "tipo": "fecha",
                "etiqueta": "Fecha de la orden de aprehensión pendiente (si hay)",
                "grupo": "Causa",
            },
            {**PERSONA_VICTIMAS, "etiqueta": "Víctima (para notificar)"},
        ],
        "variantes": [
            {
                "clave": "estandar",
                "nombre": "Estándar",
                "descripcion": "Sin audiencia: la determinación quedó firme al no impugnarse.",
                "rubro": "INFORMACIÓN DEL AGENTE DEL MINISTERIO PÚBLICO",
                "plantilla": "{{>encabezado}}Por recibido a las {{hora_recepcion|hora}} del día {{fecha_recepcion|letra}}, el oficio **{{oficio}}**, signado por "
                "{{mp_lic}} {{mp_nombre}}, Agente del Ministerio Público, relativo a la causa penal **{{causa}}**, seguida en contra de "
                "{{imputados_nombres}}, por el delito de **{{delito|mayus}}**; mediante el cual informa que{{#si fecha_determinacion}} el "
                "{{fecha_determinacion|letra}}{{/si}} se determinó {{determinacion}}, determinación que fue notificada a la víctima"
                "{{#si fecha_notificacion_victima}} el {{fecha_notificacion_victima|letra}}{{/si}}, sin que fuera impugnada dentro del plazo de "
                "diez días previsto en el artículo 258 del Código Nacional de Procedimientos Penales.\n\n"
                "En consecuencia, se toma conocimiento de lo anterior y se ordena agregar el oficio de cuenta a la carpeta administrativa "
                "correspondiente. Al haber quedado firme la determinación de referencia, con fundamento en los artículos 258, 327, fracción VI, "
                "328 y 329 del Código Nacional de Procedimientos Penales, se decreta el **SOBRESEIMIENTO TOTAL** de la presente causa penal en "
                "favor de {{imputados_nombres}}, el cual tiene efectos de sentencia absolutoria, pone fin al procedimiento, inhibe una nueva "
                "persecución penal por los mismos hechos y hace cesar las medidas cautelares que, en su caso, se hubieren impuesto."
                "{{#si fecha_orden}} Se deja sin efectos la orden de aprehensión librada el {{fecha_orden|letra}}; gírese oficio al Agente del "
                "Ministerio Público para su cancelación.{{/si}} Una vez que cause estado la presente determinación, archívese la carpeta "
                "administrativa como asunto totalmente concluido.\n\n{{>notificaciones}}{{>firma}}",
            },
            {
                "clave": "breve",
                "nombre": "Breve",
                "descripcion": "Un párrafo de sobreseimiento.",
                "rubro": "INFORMACIÓN DEL AGENTE DEL MINISTERIO PÚBLICO",
                "plantilla": "{{>encabezado}}Por recibido el oficio **{{oficio}}** del Agente del Ministerio Público en la causa penal **{{causa}}**. Al no haber sido "
                "impugnada la determinación informada dentro del plazo del artículo 258 del Código Nacional de Procedimientos Penales, con "
                "fundamento en los artículos 327, fracción VI, 328 y 329 del mismo ordenamiento, se decreta el **SOBRESEIMIENTO TOTAL** en favor "
                "de {{imputados_nombres}}, con efectos de sentencia absolutoria.\n\n{{>notificaciones_breve}}{{>firma}}",
            },
        ],
    },
    {
        "clave": "copia_registros",
        "nombre": "Copia de registros de audio y video",
        "descripcion": "Una parte pide copia del registro audiovisual de una audiencia.",
        "preguntas": [
            *RECEPCION,
            {
                "id": "promovente",
                "tipo": "personas",
                "etiqueta": "Quién lo pide",
                "campos": ["nombre", "genero", "correo"],
                "calidad": {"m": "promovente", "f": "promovente"},
                "requerido": True,
                "notificar": "correo",
                "grupo": "Escrito u oficio",
            },
            {
                "id": "caracter",
                "tipo": "select",
                "etiqueta": "Carácter de quien lo pide",
                "por_defecto": "Agente del Ministerio Público",
                "opciones": [
                    {"valor": v, "etiqueta": v}
                    for v in ("Agente del Ministerio Público", "defensor", "asesor jurídico", "imputado", "víctima")
                ],
                "grupo": "Escrito u oficio",
            },
            {
                "id": "oficio",
                "tipo": "texto",
                "etiqueta": "Número de oficio (si es del MP)",
                "grupo": "Escrito u oficio",
            },
            {
                "id": "audiencia_tipo",
                "tipo": "texto",
                "etiqueta": "Audiencia de la que pide copia",
                "por_defecto": "intermedia",
                "grupo": "Solicitud",
            },
            {
                "id": "audiencia_celebrada",
                "tipo": "fecha",
                "etiqueta": "Fecha en que se celebró",
                "requerido": True,
                "grupo": "Solicitud",
            },
            {
                "id": "tipo_copia",
                "tipo": "select",
                "etiqueta": "Tipo de copia",
                "por_defecto": "simple",
                "opciones": [
                    {"valor": "simple", "etiqueta": "Simple"},
                    {"valor": "certificada", "etiqueta": "Certificada"},
                ],
                "grupo": "Solicitud",
            },
            {
                "id": "entrega",
                "tipo": "select",
                "etiqueta": "Cómo se entrega",
                "por_defecto": "dispositivo",
                "opciones": [
                    {"valor": "dispositivo", "etiqueta": "Exhibe un dispositivo de almacenamiento"},
                    {"valor": "correo", "etiqueta": "Por correo electrónico"},
                ],
                "grupo": "Solicitud",
            },
            {
                "id": "autorizado",
                "tipo": "texto",
                "etiqueta": "Persona autorizada para recogerla (opcional)",
                "grupo": "Solicitud",
            },
        ],
        "variantes": [
            {
                "clave": "estandar",
                "nombre": "Estándar",
                "descripcion": "Autoriza la copia y dice cómo se entrega.",
                "rubro": "SOLICITUD DE COPIA DE REGISTROS",
                "plantilla": "{{>encabezado}}Por recibido a las {{hora_recepcion|hora}} del día {{fecha_recepcion|letra}}, el {{#si oficio}}oficio número "
                "**{{oficio}}**{{/si}}{{#no oficio}}escrito{{/no}} signado por {{promovente_lic}} {{promovente_nombre}}, en su carácter de "
                "{{caracter}} dentro de la causa penal **{{causa}}**, mediante el cual solicita copia {{tipo_copia}} del registro audiovisual de "
                "la audiencia {{audiencia_tipo}} celebrada el {{audiencia_celebrada|letra}}.\n\n"
                "Agréguese el ocurso de cuenta a la carpeta administrativa correspondiente. Toda vez que es parte en la presente causa, con "
                "fundamento en los artículos 50 y 61 del Código Nacional de Procedimientos Penales, se autoriza la expedición de la copia "
                "{{tipo_copia}} del registro audiovisual solicitado, {{#si entrega=correo}}la cual se remitirá al correo electrónico autorizado "
                "del promovente{{/si}}{{#no entrega=correo}}la cual se entregará previa exhibición del dispositivo de almacenamiento "
                "correspondiente y constancia de recibo que obre en autos{{/no}}.{{#si autorizado}} Se tiene por autorizado a {{autorizado}} "
                "para recibirla en su nombre.{{/si}}\n\n"
                "**NOTIFÍQUESE.-** Únicamente, {{#cada notif_correo}}{{texto_min}}{{/cada}}, vía correo electrónico autorizado para tal efecto. "
                "Notificación que deberá realizarse de conformidad con los artículos 82, fracción I, inciso b), 83 y 87 del Código Nacional de "
                "Procedimientos Penales.\n\n{{>firma}}",
            },
        ],
    },
    {
        "clave": "cambio_correo",
        "nombre": "Cambio de correo para notificaciones",
        "descripcion": "Una parte informa un nuevo correo electrónico para recibir notificaciones.",
        "preguntas": [
            *RECEPCION,
            {
                "id": "promovente",
                "tipo": "personas",
                "etiqueta": "Quién lo pide",
                "campos": ["nombre", "genero", "correo"],
                "calidad": {"m": "Asesor Jurídico", "f": "Asesora Jurídica"},
                "requerido": True,
                "notificar": "correo",
                "ayuda": "En «correo» pon el NUEVO correo.",
                "grupo": "Escrito u oficio",
            },
            {
                "id": "caracter",
                "tipo": "texto",
                "etiqueta": "Carácter de quien lo pide",
                "por_defecto": "Asesor Jurídico",
                "grupo": "Escrito u oficio",
            },
            {
                "id": "motivo",
                "tipo": "select",
                "etiqueta": "Motivo",
                "por_defecto": "dejo",
                "opciones": [
                    {"valor": "dejo", "etiqueta": "El correo anterior dejó de funcionar"},
                    {"valor": "sustituye", "etiqueta": "Lo sustituye por otro"},
                ],
                "grupo": "Escrito u oficio",
            },
            PERSONA_IMPUTADOS,
            {"id": "delito", "tipo": "texto", "etiqueta": "Delito", "grupo": "Causa"},
            {
                "id": "articulo_delito",
                "tipo": "texto",
                "etiqueta": "Artículo del Código Penal del Estado",
                "grupo": "Causa",
            },
            {"id": "victima_nombre", "tipo": "texto", "etiqueta": "En perjuicio de", "grupo": "Causa"},
            {
                "id": "audiencia_pendiente",
                "tipo": "sino",
                "etiqueta": "¿Hay una audiencia ya señalada?",
                "grupo": "Causa",
            },
            {
                "id": "audiencia_tipo",
                "tipo": "texto",
                "etiqueta": "Tipo de audiencia",
                "por_defecto": "Audiencia Intermedia",
                "mostrar_si": {"id": "audiencia_pendiente", "valor": True},
                "grupo": "Causa",
            },
            {
                "id": "audiencia_fecha",
                "tipo": "fecha",
                "etiqueta": "Fecha de la audiencia",
                "mostrar_si": {"id": "audiencia_pendiente", "valor": True},
                "grupo": "Causa",
            },
            {
                "id": "audiencia_hora",
                "tipo": "hora",
                "etiqueta": "Hora de la audiencia",
                "mostrar_si": {"id": "audiencia_pendiente", "valor": True},
                "grupo": "Causa",
            },
        ],
        "variantes": [
            {
                "clave": "estandar",
                "nombre": "Estándar",
                "descripcion": "Autoriza el nuevo correo y recuerda la audiencia pendiente.",
                "rubro": "SOLICITUD DE {{caracter|mayus}}",
                "plantilla": "{{>encabezado}}Por recibido a las {{hora_recepcion|hora}} del día {{fecha_recepcion|letra}}, el escrito signado por "
                "{{promovente_lic}} **{{promovente_NOMBRE}}**, en su carácter de {{caracter}} dentro de la causa penal **{{causa}}**, seguida en "
                "contra de {{imputados_nombres}}{{#si delito}}, por hechos señalados como el delito de **{{delito|mayus}}**{{/si}}"
                "{{#si articulo_delito}}, previsto y sancionado sin prejuzgar por el artículo {{articulo_delito}} del Código Penal del Estado{{/si}}"
                "{{#si victima_nombre}}, cometido en perjuicio de **{{victima_nombre|mayus}}**{{/si}}; mediante el cual informa que "
                "{{#si motivo=dejo}}el correo electrónico que tenía señalado en autos para efectos de recibir notificaciones dejó de estar "
                "operando, señalando como nuevo medio electrónico el diverso{{/si}}{{#no motivo=dejo}}a partir de la presente fecha el correo "
                "electrónico autorizado para oír y recibir notificaciones es el diverso{{/no}} [{{promovente_correo}}], por lo que solicita se tenga "
                "por autorizado dicho correo y se le practiquen en él las notificaciones subsecuentes.\n\n"
                "Por tanto, de conformidad con lo establecido en los numerales 51, 82 y demás aplicables del Código Nacional de Procedimientos "
                "Penales, agréguese el escrito de cuenta a la carpeta administrativa correspondiente para que surta los efectos legales "
                "conducentes, y en cuanto a su contenido, se tiene al promovente señalando el correo electrónico precisado en el párrafo que "
                "antecede como nuevo medio para recibir notificaciones, el cual se tiene por autorizado, ordenándose que las notificaciones "
                "subsecuentes se le practiquen en el mismo.\n\n"
                "{{#si audiencia_pendiente}}Asimismo, de conformidad con lo que disponen los numerales 52 y 341 del Código Nacional Adjetivo Penal, "
                "dígasele al promovente que, vistos los registros electrónicos de este Tribunal, se advierte que se encuentran señaladas las "
                "**{{audiencia_hora|hora|mayus}} DEL {{audiencia_fecha|letra|mayus}}** para que tenga verificativo {{audiencia_tipo}}, la cual "
                "se llevará a cabo en las instalaciones de este Tribunal, " + DOMICILIO_TRIBUNAL + ".\n\n{{/si}}"
                "**NOTIFÍQUESE.-** (Únicamente) vía correo electrónico autorizado, {{#cada notif_correo}}{{texto_min}}{{/cada}}.\n\n{{>firma}}",
            },
        ],
    },
    {
        "clave": "revision_suspension",
        "nombre": "Revisión de suspensión condicional (informe del ISPJ)",
        "descripcion": "Servicios Previos al Juicio informa el cumplimiento o incumplimiento de las condiciones: se señala audiencia de revisión.",
        "preguntas": [
            *RECEPCION,
            {
                "id": "oficio",
                "tipo": "texto",
                "etiqueta": "Número de oficio del ISPJ",
                "requerido": True,
                "grupo": "Escrito u oficio",
            },
            {
                "id": "firmante_oficio",
                "tipo": "personas",
                "etiqueta": "Quién firma el oficio",
                "campos": ["nombre", "genero"],
                "calidad": {
                    "m": "Coordinador de Supervisión de Personas Adultas",
                    "f": "Coordinadora de Supervisión de Personas Adultas",
                },
                "grupo": "Escrito u oficio",
            },
            {
                "id": "tipo_informe",
                "tipo": "select",
                "etiqueta": "Tipo de informe",
                "por_defecto": "final",
                "opciones": [
                    {"valor": "final", "etiqueta": "Informe final"},
                    {"valor": "incumplimiento", "etiqueta": "Informe de incumplimiento"},
                ],
                "grupo": "Escrito u oficio",
            },
            PERSONA_IMPUTADOS,
            {
                "id": "condiciones",
                "tipo": "texto",
                "etiqueta": "Condiciones impuestas (fracciones del art. 195)",
                "por_defecto": "IV y IX",
                "grupo": "Condiciones",
            },
            {"id": "cumplio", "tipo": "sino", "etiqueta": "¿Cumplió las condiciones?", "grupo": "Condiciones"},
            {
                "id": "detalle_incumplimiento",
                "tipo": "parrafo",
                "etiqueta": "Qué informa el Instituto (resumen)",
                "ayuda": "Por ejemplo: acudió a firmar solo dos veces y no justificó sus faltas.",
                "grupo": "Condiciones",
            },
            {
                "id": "fecha_vencimiento",
                "tipo": "fecha",
                "etiqueta": "Fecha en que vencen las obligaciones",
                "grupo": "Condiciones",
            },
            {"id": "anexos", "tipo": "texto", "etiqueta": "Anexos del oficio (opcional)", "grupo": "Condiciones"},
            {
                "id": "audiencia_fecha",
                "tipo": "fecha",
                "etiqueta": "Fecha de la audiencia de revisión",
                "requerido": True,
                "grupo": "Audiencia",
            },
            {
                "id": "audiencia_hora",
                "tipo": "hora",
                "etiqueta": "Hora de la audiencia de revisión",
                "requerido": True,
                "grupo": "Audiencia",
            },
            {
                "id": "correo_ispj",
                "tipo": "correo",
                "etiqueta": "Correo de Servicios Previos al Juicio",
                "notificar": "correo",
                "destinatario": "Instituto de Servicios Previos al Juicio",
                "por_defecto": "serviciosprevios@ejemplo.gob.mx",
                "grupo": "Notificaciones",
            },
            PERSONA_MP,
            CORREO_DEFENSORIA,
            {
                "id": "victima_sociedad",
                "tipo": "sino",
                "etiqueta": "¿La víctima es la Sociedad (intereses difusos)?",
                "grupo": "Notificaciones",
            },
            {**PERSONA_VICTIMAS, "mostrar_si": {"id": "victima_sociedad", "valor": False}},
        ],
        "variantes": [
            {
                "clave": "estandar",
                "nombre": "Estándar",
                "descripcion": "Resume el informe y señala la audiencia de revisión.",
                "rubro": "{{#si tipo_informe=final}}INFORME FINAL{{/si}}{{#no tipo_informe=final}}INFORME DE INCUMPLIMIENTO{{/no}} DEL INSTITUTO DE SERVICIOS "
                "PREVIOS AL JUICIO",
                "plantilla": "{{>encabezado}}Por recibido a las {{hora_recepcion|hora}} del día {{fecha_recepcion|letra}}, el oficio **{{oficio}}**, signado por "
                "{{firmante_oficio_lic}} {{firmante_oficio_nombre}}, {{firmante_oficio_calidad}} del Instituto de Servicios Previos al Juicio, "
                "relativo a la causa penal **{{causa}}**, mediante el cual rinde {{#si tipo_informe=final}}informe final{{/si}}"
                "{{#no tipo_informe=final}}informe de incumplimiento{{/no}} respecto de las condiciones impuestas {{imputados_al}} "
                "{{imputados_nombres}} con motivo de la suspensión condicional del proceso, previstas en las fracciones {{condiciones}} del "
                "artículo 195 del Código Nacional de Procedimientos Penales, informando que {{#si cumplio}}**cumplió** con ellas{{/si}}"
                "{{#no cumplio}}**incumplió** con ellas{{/no}}.{{#si detalle_incumplimiento}} {{detalle_incumplimiento}}{{/si}}"
                "{{#si fecha_vencimiento}} El Instituto informa que las obligaciones procesales fenecen el {{fecha_vencimiento|letra}}, por lo "
                "que, de no existir resolución que prorrogue su vigencia, finalizará las labores de vigilancia en la presente causa penal.{{/si}}"
                "{{#si anexos}} Al oficio de cuenta se acompaña {{anexos}}.{{/si}}\n\n"
                "En consecuencia, se toma conocimiento de lo anterior y se ordena agregar el oficio de cuenta{{#si anexos}} y sus anexos{{/si}} a "
                "la carpeta administrativa correspondiente. Con fundamento en los artículos 52 y 198 del Código Nacional de Procedimientos "
                "Penales, se señalan las **{{audiencia_hora|hora|mayus}} DEL {{audiencia_fecha|letra|mayus}}**, a efecto de que tenga "
                "verificativo **Audiencia de Revisión de Suspensión Condicional del Proceso**, en las salas de este juzgado, "
                + DOMICILIO_TRIBUNAL
                + ".\n\n{{#si victima_sociedad}}Respecto a la víctima, la Sociedad, asume lo conducente la Representación Social, al tratarse de "
                "intereses difusos.\n\n{{/si}}{{>notificaciones}}{{>firma}}",
            },
        ],
    },
    {
        "clave": "prevencion",
        "nombre": "Prevención para aclarar una solicitud",
        "descripcion": "La solicitud no es clara o le falta algo: se previene a quien la hizo para que la aclare.",
        "preguntas": [
            *RECEPCION,
            {
                "id": "promovente",
                "tipo": "personas",
                "etiqueta": "Quién lo pide",
                "campos": ["nombre", "genero", "correo"],
                "calidad": {"m": "promovente", "f": "promovente"},
                "requerido": True,
                "notificar": "correo",
                "grupo": "Escrito u oficio",
            },
            {
                "id": "caracter",
                "tipo": "select",
                "etiqueta": "Carácter de quien lo pide",
                "por_defecto": "Agente del Ministerio Público",
                "opciones": [
                    {"valor": v, "etiqueta": v}
                    for v in ("Agente del Ministerio Público", "defensor", "asesor jurídico", "imputado", "víctima")
                ],
                "grupo": "Escrito u oficio",
            },
            {"id": "oficio", "tipo": "texto", "etiqueta": "Número de oficio o escrito", "grupo": "Escrito u oficio"},
            {
                "id": "solicitud",
                "tipo": "texto",
                "etiqueta": "Qué solicita",
                "requerido": True,
                "ayuda": "Por ejemplo, se señale fecha para audiencia de…",
                "grupo": "Escrito u oficio",
            },
            {
                "id": "que_aclarar",
                "tipo": "parrafo",
                "etiqueta": "Qué debe aclarar o completar",
                "requerido": True,
                "grupo": "Prevención",
            },
            {
                "id": "plazo_dias",
                "tipo": "numero",
                "etiqueta": "Días para cumplir",
                "por_defecto": "3",
                "grupo": "Prevención",
            },
        ],
        "variantes": [
            {
                "clave": "estandar",
                "nombre": "Estándar",
                "descripcion": "Previene, fija plazo y advierte que se tendrá por no presentada.",
                "rubro": "SE PREVIENE AL PROMOVENTE",
                "plantilla": "{{>encabezado}}Por recibido a las {{hora_recepcion|hora}} del día {{fecha_recepcion|letra}}, el {{#si oficio}}oficio "
                "**{{oficio}}**{{/si}}{{#no oficio}}escrito{{/no}} signado por {{promovente_lic}} {{promovente_nombre}}, en su carácter de "
                "{{caracter}}, relativo a la causa penal **{{causa}}**, mediante el cual solicita {{solicitud}}.\n\n"
                "Agréguese a la carpeta administrativa correspondiente. Previo a acordar lo conducente, se previene al promovente para que, dentro "
                "del término de **{{plazo_dias|letra}} días**, {{que_aclarar}}\n\n"
                "Por lo que, una vez aclarado lo que antecede, este Tribunal acordará conforme a derecho su petición; en el entendido de que, de "
                "no dar contestación a la prevención realizada en el plazo establecido, se le tendrá por no presentada su solicitud y podrá, "
                "cuando lo considere pertinente, promover de nueva cuenta.\n\n"
                "**NOTIFÍQUESE.-** Únicamente, {{#cada notif_correo}}{{texto_min}}{{/cada}}, vía correo electrónico autorizado para tal efecto. "
                "Notificación que deberá realizarse de conformidad con lo establecido en los artículos 82, fracción I, inciso b), 83 y 87 del "
                "Código Nacional de Procedimientos Penales.\n\n{{>firma}}",
            },
        ],
    },
]


def con_comunes(m: dict) -> dict:
    return {**m, "preguntas": [*COMUNES, *m["preguntas"]]}
