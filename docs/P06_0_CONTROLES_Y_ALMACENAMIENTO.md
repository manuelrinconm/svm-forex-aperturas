# P06.0 — Controles ampliados y contrato de almacenamiento propuesto

15 diciembre 2026. Código de controles: 85f2b4ade8569842ee6ccb77a3cdcabcdd0fe957. Pruebas adicionales: a52b5bf420da7bcdac498c196c472cfad17731ec. CI aislada: f5b7474f64cbd2848841d9f54ce6ddec719e2d91, [run 49597672298](https://github.com/manuelrinconm/svm-forex-aperturas/actions/runs/49597672298), job 152731982398, éxito, **14/14 pruebas** (8 originales + 6 nuevas). El checkout del job no contiene P01. SHA-256 de contrato.json observado en CI: 2ed87ed5c367f477bf61add67d124dcb5804f5b354370caacd638b6575d69447.

## Controles comprobados con ejemplos sintéticos
- Purga por fecha UTC completa, orden temporal y madurez individual de etiquetas; falta de etiqueta no es un negativo.
- Unión de cuatro métodos, sellos, soporte común, rechazo de configuración ausente y duplicados.
- G1/G2 sobre población común posterior a calentamiento; G3/G4 incluyen calentamiento y abstenciones. Presupuesto 15–25%, diferencia <=2 puntos. Un denominador vacío devuelve indefinición. La comparabilidad es una bandera de puerta, no una corrección retrospectiva.
- Cotas exactas de identificación por pesos compartidos: una misma apertura ambigua no puede ser favorable para un método y desfavorable para otro simultáneamente. Faltantes se conservan como [0,1] en sensibilidad.
- Los cuatro contrastes calculados son descriptivos sobre un plaza-año sintético; no se ha implementado el remuestreo de P06 ni la puerta de potencia.

## Esquema persistente propuesto para P06.1/P06.2
Formato CSV UTF-8, cabecera fija, salto LF, orden determinista por T UTC/plaza/método. Clave de evento: fecha local ISO, plaza, T UTC ISO Z con segundos. Nunca usar fecha local como sustituto de fecha UTC de T. Clave de emisión añade método P0–P3 y versión. Guardar nulos vacíos, nunca cero por ausencia. Enteros para cobertura, décimas de pip para medidas V2 (verificar representación exacta de fuente antes de convertir), racionales para anclas. No redondear para decidir etiquetas. Probabilidades y entradas de punto flotante: representación round-trip; finitud y dominio exigidos.

| Tabla | Columnas y reglas adicionales a clave de evento |
|---|---|
| agenda.csv | fecha UTC, C, inicio_pre60, fin_objetivo, zona, versión de reloj; una fila por evento esperado |
| entrada.csv | cobertura_pre60 válida/inválida/ausente (suma 60), disponibilidad teórica, causa, A30/R/E30/X30 sólo con soporte completo, huella fuente; nunca campos de resultado |
| resultado.csv | madurez teórica UTC, observabilidad, motivo, d/m_inf/m_sup en décimas de pip, u_inf/u_sup, Y_inf/Y_sup; d=0 conserva m nulas y u/etiquetas cero; faltante deja etiquetas nulas |
| emision.csv | método y versión, corte ajuste, hash de ajuste y de entrada, p_inf/p_sup crudas y ordenadas, tamaño/hash cola anterior, desempate, estado (calentamiento/selección/abstención/fallo), motivo, sello; sin objetivos |
| evaluacion.csv | referencias a emisión sellada y resultado, soporte de probabilidad y selección común, estado de comparación, pérdidas por extremo, motivo de ausencia |

Guardar manifiesto con huellas externas de fuente, versión de contrato, huellas de todas las salidas, tzdata, entorno y recuentos por plaza/año. Salida nueva, no sobreescribir. Validar igualdad de agenda, claves, máscaras, intervalos y dominios; cada fila de evaluación se une sólo a emisión previamente sellada. Las cuatro tablas operativas están especificadas, **la escritura y validación de archivos reales no se ha implementado**. Agenda es auxiliar. La unión de cuatro métodos actual es una prueba conservadora: fallo se reporta y no se elimina silenciosamente del denominador; la futura capa persistente debe registrar las filas de fallo y cobertura individual.

## Decisión pendiente del propietario
Ratificar la propuesta inicial sin modificar V2/V2.1: anclas de Astra (Tokio 5.5/4.6, Londres 10/8.5, Nueva York 113/15 y 7.7 pips), cuatro entradas, 20% objetivo y tolerancias, margen >5 puntos, Brier, memoria 60, lambda .01, protocolo idealizado y aclaración de calentamiento. No representan condiciones de negociación ni definición universal de calidad. Proponer preparación de etiquetas exclusivamente 2016–2019 (anclaje 2016–2017 y piloto 2018–2019); verificar 1556 pares y 211/232 inequívocos/posibles. No ejecutar P06.1 hasta autorización explícita. P06.2 requiere autorización expresa para ajuste, P06.3 requiere presupuesto y simulación, P06.4 separada. Certificación temporal y latencia pendientes. La comprobación de invariancia sobre barras crudas exigiría autorización y material adicional. P05.5 y reserva 2025–2026 cerradas. Sin backtesting.
