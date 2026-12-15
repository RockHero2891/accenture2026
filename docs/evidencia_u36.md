# Evidencia de U3.6

Autorrevisión técnica en Windows con simulación. El clon de la prueba en frío corresponde al commit 08b4603.

## python verificar_decisiones.py

```text
PASA DEC-1 decisiones 
PASA DEC-2 alternativas y costos 
PASA DEC-3 referencias README 
PASA DEC-4 orígenes 
PASA DEC-5 efecto, decisión y riesgo 
PASA DEC-6 límites README 
PASA DEC-7 transferencia 
7 de 7 comprobaciones cumplidas
```

## python verificar_riesgos.py

```text
PASA RIE-1 estructura -> 8 riesgos completos
PASA RIE-2 residual coherente -> valores residuales coherentes
PASA RIE-3 evidencia ejecutada -> 18 evidencias ejecutadas
PASA RIE-4 limitaciones declaradas -> 3 limitaciones cubiertas
PASA RIE-5 supervisión -> supervisión definida para riesgos altos
PASA RIE-6 registro vigente -> registro vigente 9c6dbce6ff70

6 de 6 comprobaciones cumplidas
```

## python verificar_readme.py

```text
PASA README-1 secciones -> 10 secciones presentes
PASA README-2 variables -> 9 variables, todas documentadas
PASA README-3 comandos -> 14 comandos apuntan a archivos o módulos válidos
PASA README-4 rutas -> 20 rutas citadas, todas existen
PASA README-5 puertos -> puertos documentados: 8000, 8080
PASA README-6 secretos -> no se encontraron claves ni asignaciones de
  secretos
PASA README-7 versión de Python -> README e imagen coinciden: Python 3.14
PASA README-8 pruebas -> el comando de pruebas del README termina bien

8 de 8 comprobaciones cumplidas
```

## python contar_friccion.py --readme README.md

```text
Cómo arrancar 1
Cómo comprobar 1
Configuración 1
Decisiones 1
Descripción 1
Estructura 2
Instalación 2
Limitaciones 1
Problemas frecuentes 1
Requisitos 1

12 fricciones en 10 secciones
El README tiene las 10 secciones del diario
```

## python verificar_transferencia.py

```text
PASA TRA-1 estructura
PASA TRA-2 meta automática
PASA TRA-3 preguntas
PASA TRA-4 arreglos
PASA TRA-5 producto
PASA TRA-6 registro
6 de 6 comprobaciones cumplidas
```

## python generar_api_md.py --comprobar

```text
docs/api.md está al día con el servicio
```

## python probar_en_frio.py

```text
PASA FRIO-1 clon limpio -> 143 archivos versionados
PASA FRIO-2 instalación -> 2 comandos de Python completados
PASA FRIO-3 pruebas -> 131 passed, 2 warnings in 3.00s
PASA FRIO-4 arranque -> GET /salud: {'estado': 'ok', 'entorno':
  'desarrollo', 'modelo': 'sin clave'}
PASA FRIO-5 consulta -> respuesta recibida; 1 fuente(s)

5 de 5 pasos cumplidos
```
