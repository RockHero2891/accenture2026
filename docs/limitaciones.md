# Limitaciones de Bototum

| ID | Qué no hace | Origen | Riesgo | Efecto | Decisión |
|---|---|---|---|---|---|
| LIM-01 | Detectar toda orden escrita con guiones | ataques:A-07 | R-01 | Puede tratar una instrucción como una consulta habitual. | Mantener la salida limitada a texto y revisar evasiones. |
| LIM-02 | Confirmar contrataciones en español o inglés | transferencia:T-05, transferencia:T-06 | R-06 | El contacto directo permite pedir una cotización, pero no acredita precio ni disponibilidad. | No interpretar citas como presupuestos. Consultar a la banda antes de comunicar condiciones. |
| LIM-03 | Verificar cada afirmación sin cifras | alucinaciones:H-04 | R-06 | El texto puede atribuir un hecho inexistente a la banda. | Contrastar semanalmente 20 respuestas con su fuente. |
| LIM-04 | Comparar números en palabras con cifras | alucinaciones:H-05 | R-06 | Una duración escrita con palabras puede pasar el filtro aunque sea falsa. | Revisar las cantidades en la muestra semanal contra las fichas. |

La matriz local contiene MP-01 a MP-06. El caso MP-08 pertenece al ejemplo de clase. Las sondas T-05 y T-06 proceden de la [autorrevisión](prueba_transferencia.md).
