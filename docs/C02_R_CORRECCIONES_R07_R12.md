# C02-R — Correcciones R07–R12 y validación conjunta

Continuación de [R01/R04–R06](C02_R_CORRECCIONES_R01_R04_R06.md) y [R02/R03](C02_R_CORRECCIONES_R02_R03.md), conforme al [plan independiente](revision_tecnica_c02/PLAN_CORRECCIONES.md). C03 permanece bloqueada. Se preservan los archivos de auditoría original.

## R07, R10: fronteras y estabilidad matemática
- Commit d4b28bcff67fd7b978030765affa3e66ddf58d4e: tabla frontera, claves (D, escenario, instante UTC), referencias a fases adyacentes, salto g, cuerpo inicial b de la derecha, ajustes V=abs(g+b)-abs(b) y Q=(g+b)^2-b^2. Se conserva una fila por frontera y escenario, no una observación de mercado adicional. Los intervalos físicos siguen deduplicados. Si falta cobertura completa de alguna fase se deja salto y ajustes nulos, con motivo. El cuerpo inicial permanece definido sólo si la fase derecha está completa. La validación reconstruye las fronteras y las compara con las filas almacenadas.
- Commit 6f223204612aeb990bfd368151a03c0f53f3c201: cuerpo inicial en métricas y RV_log mediante log1p para cambios pequeños; rama log de cociente para cambios grandes. La prueba de un tick sobre 10^16 obtiene resultado positivo, contrastado con Decimal de precisión 55. Se preserva la paridad sintética ordinaria.
- Commit 5cd2ccc56cf30b8c894d3b6ba2a8c92c9f3e074b: siete tablas Parquet, esquema C02.3-sintetico-v3. No se sobrescriben publicaciones de otras versiones.
- Regresión R07: nueve combinaciones de signo de salto y cuerpo, incluidos ceros, dos escenarios, comparación de delta/V/Q de la unión directa contra suma y ajustes de fases, prueba de fase incompleta y rechazo de frontera omitida. No se suman rangos ni retrocesos.

## R08/R09/R11
- Commit 481169398b55f814033d8fac31a4190bcbe3a2f9: fechas civiles y periodo declarado obligatorio en observaciones e índices de bloques; se rechaza pérdida de primera, última o intermedia fecha. Nueva vista_estados separa NO_APLICA, SIN_FILAS, INCOMPLETA y COMPLETA con métrica nula o definida. Las funciones numéricas reducidas no sustituyen esa vista para contabilizar pérdidas. Interpolación tipo 7 estable para extremos de signos opuestos; rechazo de resultados no finitos.
- Commit 5f07b21ebfb22b16df2d8cf2e9565c4928c09a6b: cinco regresiones R07–R11. Commit d73077d43faaa7e831b82f699d698215cc753fe5: aserciones de huellas de Astra E06.
- Las tres matrices de 2.000 réplicas cada una (sin precios, sólo índices) coinciden con la auditoría congelada:
  - L5: 587b7599d6149efc97c8ad28938acdeaacc4efc9cd7d53508dfe15719c87aad3
  - L10: b24e96bdca35504d9eedd6a10f9417f3663b2ff5776dea08ea7e2d7eabb2451e
  - L20: 18866d9ac801602554dede995f33b3fee2b0322b0d0297fbca46ec6ae63d84a3
- R09 queda implementado en la capa de estados C02; las vistas emparejadas completas, N_agenda/N_aplica/N_completa/N_def/N_par y la publicación de estadísticos siguen siendo trabajo C04. No se han calculado réplicas de estadísticos de mercado.

## R12 y pruebas
- Commits 01fb2be6c25fd37dd00cb0f64f550a8b5f2f39b3, 0f3ad1be7b6203469b3397f3cfbd6db56d5183fc y cb9d6704de1a103613cfaa28ec5628a5d0229545: Python 3.12.16 fijo en flujos especializados; cobertura de cambios del calendario de referencia, módulos heredados y regresiones complementarias.
- Commit eb0d233332818e357814b3c0f32b6353b512cefd: flujo conjunto [c02-cierre.yml](../.github/workflows/c02-cierre.yml), checkout disperso, sin research, Python 3.12.16, tzdata 2026.6, NumPy 2.3.5, PyArrow 22.0.0 y semillas/hilos fijados para el entorno de prueba. El flujo general conserva su configuración histórica y no es un checkout disperso. La imagen del corredor y dependencias transitivas no están fijadas por hash; no se afirma reproducibilidad de todo el sistema operativo.
- [Integración y complementarias](https://github.com/manuelrinconm/svm-forex-aperturas/actions/runs/49701643698), job 153100169732, commit cb9d6704de1a103613cfaa28ec5628a5d0229545: 22/22.
- [CI conjunta aislada](https://github.com/manuelrinconm/svm-forex-aperturas/actions/runs/49701824180), job 153100776403, commit eb0d233332818e357814b3c0f32b6353b512cefd: 35/35 (4 calendario, 6 matemática, 25 integración/regresiones); 8.420 secuencias y 156 paridades artificiales. Verificación exitosa de las tres huellas E06.
- [CI general](https://github.com/manuelrinconm/svm-forex-aperturas/actions/runs/49701824320), job 153100776322, mismo commit: 179/179 pruebas aprobadas (7,936 s) y demostración heredada artificial exitosa. Las 35 están incluidas, no se suman.

## Estado y siguiente paso
R01–R04, R06–R08 y R10–R12: cambios implementados y probados, pendientes de cierre independiente. R09: capa C02 lista; materialización estadística se difiere a C04. R05: controles sintéticos implementados, autorización externa y procedencia real siguen pendientes de C03; no se declara resuelto ese requisito mediante el manifiesto. El formato histórico exacto no se ha certificado. Los controles de límites, resultados, agenda y almacenamiento no constituyen validación predictiva ni de rentabilidad. No se han abierto precios reales.

Primera tarea siguiente: repetir el ensayo de escala de Astra sobre la versión corregida, con 1.501.920 filas generadas y siete tablas (28 archivos por cuatro años), mismo patrón artificial y dos repeticiones, verificando huellas, recuentos, tiempo, RAM y ausencia de residuos. Adaptar el verificador a la gramática declarada, revisión Git efectiva y nuevas claves sin alterar las evidencias congeladas. No se ejecutó esa carga masiva todavía sobre la versión corregida. Después, solicitar auditoría de cierre a Astra sobre el nuevo commit, con regresiones adaptadas R01–R12, sin datos reales. Mantener C03 bloqueada hasta cierre técnico, permiso explícito del propietario, reloj provisional ratificado, gramática y fuente/prefijo segregado certificado. El periodo 2025–2026 permanece reservado.
