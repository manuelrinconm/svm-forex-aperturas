# Guía vigente de continuidad — investigación EUR/USD (SVM Forex Aperturas)

Corte: 21-12-2026 (Colombia). Repositorio: `manuelrinconm/svm-forex-aperturas`. Rama científica: `research/caracterizacion-sesiones`. Este documento prevalece para la continuidad de la línea R16 sobre las notas históricas de README. El repositorio svm-forex-quant (S00–S06) es una línea de software distinta; sus autorizaciones, gates y estados no se modifican por este documento.

## 1. Ratificación de Manuel

Tras recibir R16.14-B0, Manuel expresó: «Ratifico y solicito se documente en github para que un chat nuevo sepa en donde vamos y que sigue.» Se registra su aprobación de las dos líneas propuestas:
1. Confirmación científica prospectiva del efecto geométrico, mantener GEOM_R50 congelado, protocolo de al menos dos años completos.
2. Investigación de una mejora predictiva incremental sobre un control fuerte que ya conoce las distancias a objetivos (DIST_ATR), buscar información adicional con hipótesis preespecificada en vez de repetir indiscriminadamente transformaciones OHLC.

La decisión reduce explícitamente el alcance de la primera confirmación: ocho contrastes geométricos primarios frente a NEUTRAL, conservando ajuste multiplicidad de 16. Los contrastes DIST_ATR serán secundarios/exploratorios en esa confirmación; no se declara superioridad incremental. El gate original de 16 queda como referencia científica no aprobada, no como un PASS. Ratificación de dirección científica, no autorización de adquisición, gasto, calentamiento 2025–26, operación ni fecha de corte prospectiva. Preparar el nuevo protocolo antes de etiquetas nuevas.

## 2. Pregunta científica y definiciones inmutables

Objetivo: estimar bilateralmente el tamaño de las máximas excursiones de cada fase desde su apertura y actualizar su distribución conforme avanza la fase, con confianza cuantificada. No confundir con predecir cierre, dirección de precio futuro, recorrido limpio o rentabilidad.

- O = precio de apertura fijo; A=max(H)-O y B=O-min(L), en pips, positivos o cero, incluyendo apertura en extremos. R=A+B. Cinco fases no solapadas TK, TK+LD, LD, LD+NY, NY, calendario C03 DST; EURUSD M1 BID de Dukascopy.
- Al tiempo h=5/15/30/60 min (si duración>h): C=último cierre disponible, d=C-O, a/b extremos ya observados; F_U/F_D excursiones futuras respecto de C. GEOM_R50 proyecta A=max(a,d+F_U), B=max(b,-d+F_D) para cada par reflejado con igual masa. No atribuir dirección futura a la asimetría geométrica.
- Objetivos 10/20/30/40 pips desde O, cuatro estados coherentes ninguno/sólo A/sólo B/ambos. Sólo cuando ambos objetivos siguen pendientes computar pérdidas primarias. No cambiar ancla a C. Adversidad de otros experimentos = desplazamiento contra entrada fija, no retroceso interno favorable; GEOM_R50 mide alcance, no limpieza ni orden.
- C122 RAW predice R50 preapertura. GEOM_R50 es SYM exacto R16.4: 252 fases cerradas del mismo tipo/duración, fallback mismo tipo; mínimo 30, abstener si insuficiente. Escalar pares por R50/mediana(R_hist/ATR_hist) tras normalizar por ATR histórico. Actualizar memoria solamente con información cerrada; conservar pesos. NEUTRAL iguala masas exclusivas arriba/abajo, DIST_ATR incorpora geometría con escala ATR. HIST_R50 es diagnóstico.

## 3. Estado verificado y evidencia

| Etapa | Estado | Documento |
|---|---|---|
| R09-D1/D2/D3 | Amplitud: HGB_C122 Q_FASE252 retenido | [Distribución](R09_D1_DISTRIBUCION_AMPLITUD.md), [calibración](R09_D2_RESULTADOS.md) |
| R12.1 | Validación cronológica fuera de muestra 2025–26: amplitud y SIM_R50, no GEOM_R50; no confundir modelos | 2.504 fases reportadas: 2025=1294, 2026=1210 |
| R14.5–6 | HIST_TRAY objetivo limpio, automatización técnica separada del objetivo bilateral | [R14.5](R14_5_RESULTADOS.md), [R14.6-B](R14_6_B_RESULTADOS.md) |
| R16.1–12 | Investigación de asimetría OHLC, BID/ASK, indicadores, niveles, momentum, semivarianzas, regímenes; no mejora direccional incremental robusta a distancia igual | [Integración de evidencia R16.13](R16_13_INTEGRACION_EVIDENCIA.md) |
| R16.14-A | PASS técnico, reproducción completa, congelación y registro local. Validez prospectiva pendiente | [Dictamen A](R16_14_A_DICTAMEN_GEOM_R50.md) |
| R16.14-B0 | Planificación de potencia ejecutada, ratificación de las dos líneas registrada aquí | [Protocolo](R16_14_B0_PROTOCOLO_POTENCIA.md), [dictamen](R16_14_B0_DICTAMEN_POTENCIA.md) |
| R16.14-B1 (nombre propuesto para continuidad) | PENDIENTE: formalizar protocolo geométrico y prerrequisitos de captura | ver sección 5 |
| R16.15 (nombre propuesto) | PENDIENTE: diseño de búsqueda incremental con nuevas fuentes/hipótesis | ver sección 5 |

R16.13: 576 contrastes reutilizando histórico; 17 PASS de sus familias originales, no 17 descubrimientos independientes. R16.14-A: 11.237 fases elegibles, 25.264 actualizaciones OOF dependientes (6.449 fases distintas 2020–24, 262 semanas), máximo error de paridad probabilística 2.6645e-15, 32 agregados replicados, 24 pruebas de bitácora PASS más replay integrado. No autentica feed/reloj externo ni valida latencia prospectiva. 
R16.14-B0: reducción de pérdida de diferencia vs NEUTRAL 6.117/9.896/14.559/20.147% a 5/15/30/60 min; Brier conjunto vs NEUTRAL 2.628/4.233/6.140/8.223%; Brier conjunto vs DIST_ATR 1.146/1.142/1.219/1.353%, exploratorio. Frente a DIST_ATR error diferencia prácticamente igual. Potencia 90% conjunta bajo efectos históricos: máximo 32 semanas para familia geométrica; 822 semanas (15.81 años) para los 16 coprimarios, ~20.233 fases a densidad histórica. Para efecto hipotético incremental 1.5%: 164 semanas, 2%: 138 semanas. Son proyecciones HAC normal multivariada de histórico (no garantía, no descubrimiento ni evaluación futura); dos años mínimos se conservan para diversidad/estabilidad. El proyecto no demuestra aún orientación preferente del futuro desde C a igual distancia, ni retorno económico, novedad universal o viabilidad comercial.

## 4. Artefactos y reproducción privada

- ZIP de integración R16.13: [R16_13_integracion_evidencia.zip](https://chatgpt.com/library?file_id=libfile_1597fca157908191993c6a41e24c61df&account_id=personal).
- ZIP congelación: [R16_14_A_congelacion_GEOM_R50.zip](https://chatgpt.com/library?file_id=libfile_316a69dde3bc81919212d2696e2f16ce&account_id=personal).
- ZIP potencia: [R16_14_B0_potencia_prospectiva.zip](https://chatgpt.com/library?file_id=libfile_4b2f3c0bf04c8191b4af71876bca2d11&account_id=personal).
- A: commit 6801389b84e8279b0756346e00dcd1e4eecd9f66; protocolo f2d90f89d6bb0e7e074cf580b111268b638fa60a. B0: protocolo 3fa58c869fde127d17b46e0002c78faeba16061b, resultados 24196682bf4af46ee51c2c62f350946c5eda37f7.
- Estado JSON GEOM_R50 al 2024-12-31 22:00 UTC: 8692 entradas, SHA256 2e4de644a3df0f7550613ac00fd34972c3f500fdb20cfb5e0497aecccb954121; pesos R50 SHA256 9ef1f7c6bed12597859e238be799a7018907e548a7ac9549753d1ab5d8c49009. No usar el estado calentado de HIST_TRAY R14.6-A como si fuera GEOM_R50.
- Pérdidas R16_14_A/resultados/perdidas_pareadas.csv, SHA256 fe50d14576909c9b198dc6dc552ac8ab2b132687e6a7deb7fc0ff2559754db87. ZIP B0 contiene potencia.py, protocolo, informe, covarianzas, influencias semanales e instrucciones. Verificar manifiestos y entorno antes de reproducir. No subir datos crudos ni pesos privados a GitHub.
- Ubuntu WSL del usuario: ~/proyectos/svm-forex-aperturas, entorno ~/.venvs/svm-aperturas-r14; datos locales BID/ASK en /mnt/c/Users/manue/OneDrive/Documentos/Estrategia SVM Quant/Datos, archivos EURUSD_1 Min_Bid_2016.01.01_2026.12.08.csv y correspondiente Ask. Último dato BID conocido 2026-12-08 01:59 en archivo; confirmar zona y recepción, no asumir cobertura posterior. Los ZIP más recientes están en Library, no asumir que se descargaron a Ubuntu. No se requiere Ubuntu para redactar protocolos.

## 5. Siguientes pasos exactos (no ejecutados)

### R16.14-B1 — prioridad inmediata: protocolo confirmatorio geométrico y preflight
1. Redactar nuevo protocolo que formalice la ratificación antes de utilizar etiquetas nuevas. Ocho contrastes primarios, 2 pérdidas (error cuadrático de pA-pB, Brier cuatro estados) × cuatro h frente a NEUTRAL; ajuste bilateral Bonferroni familiar 95% conservador de 16. Éxito conjunto: cada límite inferior de reducción relativa >0 y estimación >=1%; no decir que IC prueba reducción >=1%. DIST_ATR y otros diagnósticos secundarios, no promoción automática. Peso igual por fase/h, pares completos comunes, objetivos ambos pendientes, faltantes explícitos. Bloques de semanas, bootstrap circular 8 semanas 50.000 réplicas; sensibilidad 4 y 13, reglas del B0. Mantener no inferioridad de 0.5% como antecedente del gate total, no criterio nuevo para familia geométrica.
2. Fijar prospectivamente fecha y duración (al menos dos años naturales completos como propuesta de diseño), muestra esperada ~2.560 fases, fin fijo no condicionado al rendimiento, cobertura >=95% emisión elegible y >=95% adjudicación de emisiones con objetivo pendiente por año/h (propuesta B0 a formalizar); no análisis intermedios de rendimiento. Incumplimiento de cobertura=INCONCLUSO. No sumar horizontes/objetivos como fases independientes. Asegurar que el alcance y gate definitivo se documenten y ratifiquen antes de empezar.
3. Inventariar fuente, continuidad, posibilidad de adquisición y licencia; verificar reloj, tiempo real de disponibilidad, latencia extremo a extremo, anclaje externo verificable del registro, restauración. Decidir con Manuel calentamiento explícitamente autorizado sin evaluación ni reajuste (2025–26 ya consultado en otras líneas) o arranque en frío con abstención. No confundir replay histórico con observaciones prospectivas. La brecha entre último dato y arranque sigue pendiente. No iniciar captura/compra no autorizada; pedir decisión específica si falta acceso.
4. Sólo después de superar preflight y cierre protocolario, iniciar R16.14-B confirmatorio prospectivo en fechas realmente nuevas, con modelo intacto. Si no hay datos o capacidad verificable, dejar BLOQUEADO y continuar diseño de línea incremental. Reportar métricas al final, con cobertura, calibración y resultados negativos.

### R16.15 — investigación incremental paralela, propuesta de numeración
Antes de entrenar: diseñar comparación preespecificada de señales nuevas orientadas al futuro desde C, no al alcance geométrico ya conocido. Inventariar disponibilidad de cotizaciones sincronizadas de otros pares, datos tick u otras fuentes; no asumir acceso a calendario económico. Controlar fugas, timestamp de disponibilidad, costes/licencia, colinealidad y dependencia entre pares. Ensayar contra DIST_ATR y GEOM_R50 en histórico de desarrollo 2016–24 y walk-forward; fijar familias, métricas, márgenes y corrección de multiplicidad previamente. Exigir incremento real frente a ambos controles y estabilidad, con control a distancias iguales; si no mejora, registrar negativo y detener esa hipótesis. No usar 2025–26 como reserva virgen ni usar futuro prospectivo para ajuste. Un 2% incremental es objetivo hipotético para planificación, no eficacia demostrada. Cualquier candidato nuevo se versiona aparte y necesita su propia validación; no sustituye GEOM_R50 congelado. No abrir nuevas búsquedas indiscriminadas OHLC.

## 6. Mensaje para otro chat

> Continuemos la investigación EUR/USD SVM Forex Aperturas. Lee https://github.com/manuelrinconm/svm-forex-aperturas/blob/research/caracterizacion-sesiones/docs/PROJECT_TRACKER_HANDOFF.md y verifica la rama vigente y los últimos dictámenes de GitHub. Manuel ratificó las dos líneas tras R16.14-B0 el 21-12-2026. Retoma R16.14-B1, protocolo geométrico prospectivo y preflight, y diseña la línea incremental R16.15 sin alterar el modelo congelado. Relee los ZIP privados si necesitas reproducir; informa primero el alcance y bloqueos. No reentrenar, adquirir datos, calentar 2025–26 ni operar sin autorización específica; no confundir evidencia histórica con prospectiva. El proyecto svm-forex-quant S00–S06 es independiente.

Este registro es la ratificación de la dirección y un plan de continuidad, no una afirmación de que R16.14-B1, R16.14-B, R16.15 o un despliegue hayan sido ejecutados.
