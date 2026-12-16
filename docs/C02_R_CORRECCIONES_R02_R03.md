# C02-R — Correcciones R02/R03 e identidad de publicación R05

Continuación de [correcciones R01/R04–R06](C02_R_CORRECCIONES_R01_R04_R06.md) y [plan de auditoría](revision_tecnica_c02/PLAN_CORRECCIONES.md). C03 sigue bloqueada. Se preserva la evidencia congelada.

## R02
- Commit cc3e520425c1850c69715e53f8f0b347d5778778: calendario esperado por fecha y escenario; cotejo de jornadas, vínculos e intervalos físicos, cobertura entera no negativa, estados, geometría básica, signos, causas de nulos, episodios, ordinales, recuperación y censura. Se preservan días sin filas y fines de semana sin jornadas.
- Commit 891efa6952213044cab13e310fe0cedfeab733e1: comparación secuencial contra todas las fechas civiles del manifiesto, antes de publicar. Rechaza fechas repetidas, omitidas, fuera de orden o fuera de alcance.

## R03 y parte R05
- Mismo commit 891efa6952213044cab13e310fe0cedfeab733e1: versión C02.3-sintetico-v2. Relectura de Parquet por lotes, reconciliación diaria, orden global de claves por tabla y año, tipos, inventario previsto, conteos y SHA-256 lógico de filas normalizadas antes/después de la escritura, además de SHA-256 binario. Identificador de configuración y otro de resultado. Recibo externo de manifiesto en archivo hermano .manifest.sha256, o digest retenido por el llamador. Se comprueba todo antes de renombrar el directorio.
- La identidad declarada no equivale a firma digital ni atestación de origen. El recibo externo debe quedar bajo custodia independiente para resistir modificaciones coordinadas de archivos y recibo. El renombrado del directorio es atómico entre escritores cooperantes; el recibo y el directorio no forman una única transacción ante pérdida de energía. Un recibo huérfano bloquea una nueva publicación y requiere inspección. No se habilita permiso C03. La conciliación usa el calendario C02 ya contrastado con C01, no una segunda implementación independiente dentro de producción. Los controles no reconstruyen cada métrica a partir de precios; esa paridad sigue pendiente del piloto autorizado. La relectura es por lotes, pero su costo sobre 1,5 millones de filas no se ha vuelto a medir tras estos cambios.

## Evidencia
- [Pruebas nuevas](../tests/test_integridad_c023.py), commit 19a2b96a195f6bf28c4281ed2056f908fe519b97. D05: siete daños locales rechazados; P04: cinco agendas globales alteradas rechazadas; P05: seis metadatos alterados rechazados con digest original y digest recalculado; P06: lote perdido y mutación de RV_log sin cambio de recuento rechazados. Publicación nominal de tres fechas laborales en dos años: 18 jornadas, 12 archivos; fin de semana: seis tablas vacías, recibo y verificación. Se comprueba ausencia de restos en las excepciones inducidas.
- [CI aislada](https://github.com/manuelrinconm/svm-forex-aperturas/actions/runs/49701092257), job 153098348506, commit aa4b9986163b88e6ea6be3ad51124b3a29bd2bf8: 6/6 originales de integración, 6/6 custodia y 5/5 nuevas integridad; éxito. Python 3.12.16, tzdata 2026.6, NumPy 2.3.5 y PyArrow 22.0.0.
- [CI general](https://github.com/manuelrinconm/svm-forex-aperturas/actions/runs/49701092199), job 153098347878, mismo commit: 174/174 pruebas aprobadas en 4,972 s, demostración heredada artificial exitosa.

## Siguiente paso
R07: preservar primer cuerpo y fronteras explícitas de fases con salto, reconciliar Δ, V y Q. R08/R09: dominio exacto y causas de ausencia para vistas; R10/R11 estabilidad numérica; R12 CI aislada y dependencias. R05: queda autenticación independiente del permiso histórico y certificación de fuente para C03; no sustituirla por un manifiesto autocontenido. R01/R02/R03/R04/R06 corregidos en el alcance probado, pendientes de cierre independiente. Repetir carga artificial y revisión de Astra sobre nueva revisión antes de considerar C03.

No se procesaron cotizaciones reales, no se alteraron los derivados anteriores ni la auditoría congelada. Reserva 2025–2026 cerrada. Sin predicción, calificación, entrenamiento ni backtesting.
