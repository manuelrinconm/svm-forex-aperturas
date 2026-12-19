# C03 — Cierre integrado y continuidad hacia L11

> **Nota de continuidad · 19 de diciembre de 2026.** Este expediente corresponde a V3 histórica. Su nota incluye conservación y retrocesos internos. La definición vigente V3.1 mide únicamente la excursión contraria a la entrada. Ver [aclaración de adversidad y compatibilidad](revision_r09_7/DEFINICION_ADVERSIDAD.md). Se mantienen las fórmulas y métricas de este expediente como antecedente.

Fecha del ensayo: 17 de diciembre de 2026. Investigación EUR/USD BID M1. Este documento registra los laboratorios experimentales L08–L10.5 y el cierre integrado C03 realizado fuera del repositorio; no modifica C02, V2/V2.1 históricas ni habilita el lector productivo. La nueva V3 de jornadas completas es distinta del objetivo anterior de aperturas de 30 minutos.

## Dictamen y alcance

Apto para continuar investigación retrospectiva idealizada con V3 candidata congelada localmente. No equivale a certificación externa del feed, integración oficial de C03, validación científica fuera de muestra ni permiso de operaciones. Sin valoración humana por decisión del propietario. No reoptimizar en 2016–2024. Reserva 2025–2026 cerrada. No se ha entrenado un predictor de V3 ni realizado backtesting.

Antecedentes normativos: [C01](C01_CARACTERIZACION_INTEGRAL_SESIONES.md), [hoja de ruta](caracterizacion_integral_c01/HOJA_DE_RUTA.md), [ratificación retrospectiva](P05_0_RATIFICACION_RETROSPECTIVA.md) y [contraste temporal parcial](P05_0_RESULTADO_PARCIAL.md). El lector oficial C02.3 continúa limitado a sintéticos. La ratificación P05 no constituye confirmación externa ni disponibilidad operativa.

## Evolución de la calificación

- L08: V1, media geométrica de magnitud por rango y estructura, W120; pruebas de ventanas 60/120/252.
- L09: contraste contra movimientos de 60 minutos y regularidad Kendall; no se acredita superioridad universal. Validación automatizada, sin evaluación humana.
- L10.1: comparador simplificado QR (rango y dos retrocesos).
- L10.2: V2 usa desplazamiento máximo desde apertura, dominancia, conservación y trayectoria. Dirección por excursión dominante, no por cierre. Orden de extremos conservado como descriptor.
- L10.3: adversidad previa, tiempos a 50/80/100 %, devolución y persistencia posterior, cruces de apertura; cuatro criterios geométricos favorables/adversos.
- L10.4: 1032 configuraciones, selección cronológica 2022–2024; C1008 seleccionada en los tres años, W252. Pesos nominales 50/25/8,33/16,67 para M/D/K/T. AP macro de apertura V3 0,6263 vs V2 0,5945; general V3 0,4544 vs V2 0,4519; QR 0,5384 en criterio general. Los años ya fueron explorados: resultados no confirmatorios.
- L10.5: auditoría reproducida; H01 sensibilidad de retroceso corregida, H02 diferencia de lectura CSV explicada; conservación deficiente puede quedar compensada. Se mantiene V3 compensatoria, sin veto por cierre.

## Especificación congelada de V3

Q = sqrt(M * (3D + K + 2T) / 6). Escala 0–100. Pesos nominales no son contribuciones marginales constantes. Objetivo geométrico ex post, no probabilidad ni rentabilidad.

BID M1, ticks enteros 1e-5, pips=ticks/10. O apertura primera barra, C cierre última, H máximo de highs, L mínimo de lows. U=H-O, V=O-L, en pips; F=max(U,V), A=min(U,V), s=sign(U-V). D=100*(F-A)/(U+V). K firmada=100*s*(C-O)/F, K=clip(K firmada,0,100). Plano o empate de excursiones no calificable; A=0 no impide puntuar, FDM infinito si F>0. Conservar OHLC, F, A, rango, FDM, dirección, K firmada, secuencia y tiempos.

Trayectoria orientada por s. Cota superior de retroceso: máximo entre cero, máximo favorable previo menos mínimo orientado actual, y amplitud intrabar orientada. Cota inferior: máximo entre cero, máximo favorable previo menos mínimo actual, apertura orientada menos mínimo actual y máximo orientado menos cierre actual. Pico inicial O orientada. Dividir por U+V. Duración: mayor racha de cierres estrictamente inferiores al máximo de cierres acumulado incluyendo apertura, dividida por minutos; incluye censura. M=percentil F, Tp=percentil de profundidad superior negada, Td=percentil de duración relativa negada, T=(Tp+Td)/2. H01 cambia sólo Tp por la cota inferior con su referencia, conserva Td.

W=252 elegibles anteriores del mismo tipo/plaza/duración; ordenar por fecha y comprobar fin previo <= inicio actual. p=100*(n inferiores+0,5*n iguales+0,5)/253. Sin W, Q nula; actualizar memoria después de evaluar. Incompletos, ausentes y empates no se puntúan. No imputar. Implementación histórica float64 en pips y rango U+V en ese orden; tolerancia Q 1e-10. H02 fija pandas float_precision=None para reproducir AP histórico.

BASE: Tokio 09:00 Asia/Tokyo, Londres 08:00 Europe/London, NY 08:00 America/New_York, 540 minutos, lunes a viernes, intervalos semiabiertos, fases de partición. Sesiones solapadas no independientes. Europe/Helsinki e inicio de barra son hipótesis de fuente; reloj_confirmado=false, recepcion_historica_confirmada=false. Gramática experimental de cuatro pares decimales y 10/11 campos; lista fija de cuarentena por hash. No confundir con contrato oficial certificado.

## Resultados del cierre integrado

| Control | Resultado observado |
|---|---|
| Filas 2016–2024 | 3.367.377; válidas 3.367.239; cuarentena 138 (2020:2, 2022:134, 2023:2) |
| Piloto 2016–2019 | 1.495.080 filas; 8.344 intervalos; 8.299 completos; 3.111 sesiones completas |
| Extensión 2020–2024 | 1.872.297 filas; 10.440 intervalos; 10.295 completos; 3.846 sesiones completas |
| Paridad de cobertura | 18.784/18.784 |
| Paridad de geometría | diez campos en 18.594 intervalos completos |
| V3 reconstruida | 15.488/15.488; 6.191 sesiones y 9.297 fases; error máximo 2,842170943040401e-14 |
| Controles lector / V3 / H01 | 8/8, 8/8, 5/5 |

Estos resultados provienen de ejecución local y evidencia custodiada en el paquete, no de CI de GitHub.

Controles lector: rechazo 2025, 2026, periodo no registrado, precio incoherente, gramática 9 campos y hash erróneo; aceptación volumen entero/decimal; reflexión geométrica. V3: claves, misma elegibilidad, paridad Q, escala, alternativa dentro de cotas, sin reserva, sin puntuación incompletas ni empates. H01: principal sin cambios, alternativa paridad auditoría, envolvente, elegibilidad y número de puntuaciones. H02: AP default y compatibilidad explícita 0,5670505499168805 (n=257); round_trip 0,5670672234887639.

Prefijo 2016–2019: 88.331.665 bytes, SHA-256 497ac9f8e7e96fee24925dc258954d4638187a1f049c07978a4480bcc45eaac8.
Prefijo 2016–2024: 198.495.104 bytes, SHA-256 77f41f977529ed9636dca7e630cdb4b9d6dd2517710bb0ccdde26f943448ec15.

Formato: verificación interna favorable, certificación documental externa pendiente. Reloj: [JFTimeZone](https://www.dukascopy.com/client/javadoc3/com/dukascopy/api/JFTimeZone.html) EET +2/+3; antecedente 2520/2520 OHLC idénticos en tres fechas invernales. Contraste de 2016-03-28 y 2024-07-08 falló por DNS, sin nuevas comparaciones. Mantener hipótesis explícita. Lector candidato ejecutado localmente, no integrado: no reproduce todos los productos oficiales C02. H03 resuelto como decisión experimental compensatoria; H04 validación externa pendiente; H05 parcialmente resuelto.

## Custodia y reproducción

Paquete local entregado al propietario: C03_cierre_integrado_V3.zip, SHA-256 d78335a259c5d3b36d91e271b834eeaec2544a7d0cf2d70c98c06b59fe90fb7f. Verificados los 22 archivos listados en SHA256SUMS. Python 3.13.5, pandas 2.2.3, numpy 2.3.5. No se publican cotizaciones originales, referencia M1 segregada ni reserva.

Archivos clave del paquete (SHA-256):
- V3_CONGELADA.md ba5261bcf8ef9ea125941d0fc0d367bae108fe8bdc9e54171f7247e35847a252
- V3_reconstruida.csv 4cf94ee98a9037bd23d75ed7f87cb40ddaf579b5f6fdb2ca4f8b0cd6327dcdc4
- lector_c03.py 218f2b5a6aa2b9afb62a884638cd81ccc914b42f2582fcf26774748c02565f72
- congelar_v3.py 957699a40cab30c5f6d93e97e310cb37f1d3ce15e759a68c00c10142367699b5
- manifest_entrada.json 91b743fa7e952136d1ce4c96d525a18258c826f966a8ddc395370c6fa067e982
- cuarentena_fija.json 514c0f1b19a5a183177e432ec53b6185c382f073841e6e389d749b5ba318070d

El paquete requiere los archivos anuales segregados y matrices L10.2/L10.4/L10.5 para reproducir integralmente. Desde el paquete: python lector_c03.py /ruta/insumos piloto --periodo piloto; repetir extension --periodo extension; python congelar_v3.py /ruta/insumos .; python contraste_reloj.py (sólo contraste de fechas autorizadas, necesita red). No confundir esta evidencia local con un artefacto publicado en GitHub.

## Continuidad L11 y reserva

L11.1: preparar X exclusivamente con datos disponibles 30–60 minutos antes de apertura (definir corte y latencia, mantener hipótesis idealizada), unir por fecha/plaza al objetivo V3 al cierre, auditar completitud, máscaras, ausencia de fuga, solapes y purga temporal. Usar 2016–2024 únicamente. Definir protocolo antes de ajustar, mantener referencias ingenuas, distinguir regresión de clasificación. No usar componentes V3 de la sesión futura como predictores. L11.2: modelos, incluida SVM, con walk-forward y ajustes únicamente en entrenamiento; separar selección y evaluación, comparar referencias. No inferir rentabilidad. No reabrir optimización descriptiva sin hallazgo material.

Validación confirmatoria V3 (borrador, no ejecutada ni ratificada): exige autorización específica para reserva segregada 2025–2026 hasta último día íntegro disponible. Inicializar W con 252 elegibles históricos por estrato; actualizar cronológicamente. Comparador primario V2 W252, secundarios V2 W120, V1, QR, rango y dominancia. Cuatro criterios apertura (10,5),(20,5),(20,10),(30,10) pips, alcanzar favorable antes que adverso, 45 de 60 cierres posteriores conservan >=50% del umbral, ambos signos; orden intraminuto irresoluble -1, excluir del primario y sensibilidad todos positivos/negativos. Si no quedan 60 cierres, negativo según L10.3. Criterio general G60 y |Kendall| con q75 por plaza fijados 2020–2024: G60 usa ventanas de cierres 60 min, desplazamiento >=10 pips y adversidad <=5 pips, ambos signos. Reportar soporte común, prevalencia, exclusiones, estratos. Primario diferencia de AP macro equitativa en cuatro criterios y estratos año/plaza vs V2 W252; 2000 bootstrap semanales dentro de año, pesos comunes por plaza, semilla 20261217. Éxito propuesto límite inferior IC95% >0; guardarraíl general >=-0,03 (margen normativo pendiente de aprobación). Sin ambas clases en algún estrato, declarar evidencia insuficiente para primario completo. No ajustar tras abrir reserva; cambios exigen otra reserva. Distinguir validación temporal del constructo y de utilidad económica.

Pendientes no bloqueantes para diseño retrospectivo: integración oficial C03 bajo revisión Git, contraste estival y certificación externa, ratificación del protocolo confirmatorio. No declarar estos puntos cerrados por esta publicación. La primera actividad es L11.1 con evidencia de custodia y sin reserva.
