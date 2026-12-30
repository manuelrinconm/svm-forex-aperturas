# R19.4 — modelo compartido G y potencia interna H5

Preparación autorizada. No entrenar con datos reales hasta nueva autorización.
Ejecutar únicamente `bash verificar_R19_4.sh DATOS PYTHON`. Resultado esperado
INPUTS_VERIFIED_NO_TRAINING. Verifica las huellas originales R19.0–3,
reconcilia las elecciones y contrastes de R19.3, comprueba paridad H1–H4
y las matrices PRE1/PRE2, sin ajustar candidatos. No se necesitan datos M1.
Las matrices auditadas contienen 2006–2024 y base.authenticate recorta antes
de modelar a 2006–2019. No evaluar 2020–2024 ni leer 2025–2026.

R19.3 mostró mejora observada H1 5,63%, pero cotas por faltantes y potencia
insuficientes. H2 –0,052 pp, H3 +1,683 pp, H4 +2,810 pp. Potencia conjunta
48,235% (observados), 34% (cota adversa), bloques de cuatro semanas.
Sesgo observado +3,127 pp, extremo superior +5,550 pp, ECE 3,127 pp.
G es exploratorio. Aun si H5 interno es favorable, G no puede promoverse sin
que L supere H2–H4 y las guardas del protocolo en la evaluación exterior.

## Especificación congelada

Apilado de los siete pares sin identificador de par ni entradas nuevas.
Objetivo R/ATR; pesos N*A/(7*sum(A del par)) según el prerregistro.
Cinco HGB cuantiles con PARAM de R19.1, cuatro cortes 2016–2019, embargo
estricto anual, solo etiquetas resueltas. 20 ajustes, PRE2 usa los mismos
pesos ajustados de PRE1. Cuantiles crudos registrados y luego acotados y
ordenados. Historias OOF independientes por par y por modelo, de 252 por fase
cuando todas tienen 100, o últimos 500 del par. Causalidad, cuantiles y
excedencias coherentes. C122/B0 congelado.

H5 compara G vs L en 3910 aperturas internas 2017–2019, sin filtrar ninguna.
Ganador máximo p40 con desempate SHA congelado. Sin imputaciones, extremos
de datos faltantes y diferencias cero cuando coinciden los ganadores.
Guarda ratio de medias simples de Brier G/L <= 1,01, margen H5 de +2 pp,
IC99 positivo incluso en cota desfavorable; potencia marginal >=80%.
Bootstrap circular por bloques 4 semanas y 2/8 para sensibilidad, 20.000
réplicas, semilla 67, por año; potencia proyectada a cinco años con efecto
inyectado de 2 pp. Criterios externos del prerregistro permanecen intactos.
Reporte de H5, sesgo, ratio Brier en escenarios observado, desfavorable,
favorable (para sesgo segundo/tercero son los extremos inferior/superior).
La inferencia es condicional a pronósticos fijos. PRE2 genera G para siete
pero no compara H5 de siete por falta de L/B0 PRE2 de EURUSD.
Se reportan métricas por par y objetivos, CRPS y cuantiles originales y
empíricos, selección y desenlaces separados. Sin backtesting ni dirección.

Tras autorización del entrenamiento, sustituir --verify por --execute,
añadir --authorization R19.4_SHARED_TRAINING_AUTHORIZED y cambiar el
directorio de salida a uno nuevo R19_4_resultados_*. Si falla control,
detenerse. No promover modelos ni ejecutar R19.5 sin permiso.
