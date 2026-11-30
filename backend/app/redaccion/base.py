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


def con_comunes(m: dict) -> dict:
    return {**m, "preguntas": [*COMUNES, *m["preguntas"]]}
