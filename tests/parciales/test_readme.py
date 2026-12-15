"""Pruebas unitarias del verificador de documentación técnica."""

import verificar_readme as verificador


BASE = """# Asistente RAG
## Requisitos
x
## Instalación
x
## Configuración
x
## Cómo arrancar
x
## Cómo comprobar
x
## Pruebas
x
## Decisiones técnicas
x
## Limitaciones
x
## Estructura del repositorio
x
## Problemas frecuentes
x
"""


def test_readme_completo_pasa():
    ok, evidencia = verificador.secciones_presentes(BASE)
    assert ok and "10 secciones" in evidencia


def test_secciones_faltantes_se_mencionan():
    ok, evidencia = verificador.secciones_presentes(BASE.replace("## Limitaciones\nx\n", ""))
    assert not ok
    assert "Limitaciones" in evidencia


def test_normaliza_tildes_y_mayusculas():
    assert verificador.normal("Cómo ARRANCAR") == "como arrancar"


def test_ruta_inexistente_se_nombra():
    ok, evidencia = verificador.rutas_validas("Consulta `docs/archivo_que_no_existe.md`.")
    assert not ok
    assert "docs/archivo_que_no_existe.md" in evidencia


def test_sin_rutas_no_pasa_en_vacio():
    ok, _ = verificador.rutas_validas("Este texto no cita rutas del proyecto.")
    assert not ok


def test_comando_a_script_inexistente_falla():
    ok, evidencia = verificador.comandos_validos("```text\npython no_existe.py\n```")
    assert not ok
    assert "no_existe.py" in evidencia


def test_asignacion_de_secreto_se_detecta():
    ok, _ = verificador.sin_secretos("GEMINI_API_KEY=valor_de_ejemplo")
    assert not ok
