# R19.5 — evaluación retrospectiva única 2020–2024

Autorizada solamente preparación y documentación. Ejecutar
`bash verificar_R19_5.sh DATOS PYTHON`. Recibo esperado INPUTS_VERIFIED_NO_TRAINING.
Usa matrices auditadas 2006–2024 y pronósticos históricos ya congelados,
sin formar pronósticos nuevos ni evaluar desenlaces exteriores en --verify.
Autentica informes, CSV, paridad H1–H5 internos, cortes, máscaras y B0.
No abre panel M1 ni años reservados. Cualquier discrepancia exige detenerse.

Para la ejecución real, se necesita autorización separada. Cambiar
--verify a --execute (interfaz r19_5.py), añadir
--authorization R19.5_OUTER_EVALUATION_AUTHORIZED y crear directorio nuevo
R19_5_resultados_*. Máximo 175 ajustes (seis L x cinco cuantiles x cinco
años y un G x cinco cuantiles x cinco años), sin volver a entrenar
2016–19, EURUSD L reutiliza B0 original tanto interno como exterior.
r19_5_base.py y r19_5_shared.py derivan de r19_1 y r19_4, ampliando solamente
el ámbito temporal de lectura/ajuste hasta 2024. Hiperparámetros, objetivo,
peso y cuantiles sin modificación. Ajuste anual expansivo con embargo
estricto, PRE2 reusa pesos PRE1. Las emisiones históricas originales
2016–19 alimentan las distribuciones posteriores. Reconstruir y cotejar
cada soporte interno por SHA, todos los cuantiles, probabilidades y CRPS.
Pruebas de prefijo y mutación de futuro en cada año. Sin modificar los
pronósticos OOF originales ni evaluar modelos alternativos.

H1–H5 en 6525 aperturas; la agenda auditada indica 100% de elegibilidad
simultánea. Si falta alguna emisión PRE1 esperada o falta FIJO mínimo 100
comunes, detener para examinar divergencia, sin reducir universo ni
descartar casos. PRE2 genera sensibilidad por par, seis para L y siete G,
sin contraste H5 de siete (B0 EURUSD PRE2 no disponible). Sin ajustes extra.
H1 en los seis nuevos pares; H2–H4 L vs ATR_DIST, FREQ252 y FIJO; H5 G vs L.
Comparar máximos p40, desempate SHA-256 anterior; conservar elecciones,
faltantes, cotas adversas/favorables y contrastes pareados. FIJO reconstruido
por las tres anualidades anteriores, embargo. El bootstrap conjunto usa
semanas calendario UTC, circular por año, 20000 réplicas semilla 67,
bloques cuatro y sensibilidades dos/ocho, IC99 Bonferroni familia cinco.
Las métricas se reportan también por fase/año/par/margen y objetivo.
Cotas de sesgo son mínimo y máximo, no siempre peor/mejor. Brier ratio
G/L igual a cociente de medias simples por par (no promedio de cocientes).
Control mínimo 40 descriptivo; no sustituye los controles principales.
Sensibilidad PRE2 Brier por par, no comparaciones de universos distintos.
No optimizar umbrales ni hacer backtesting, dirección o uso operativo.

Potencia interna sellada en los informes originales, no reestimada tras
ver exterior. Usar escenarios observados para sus guardas y reportar
todos escenarios; IC99 adverso debe ser positivo, márgenes 1% H1, 2 pp
H2–H5, H1 cuatro/seis positivos, ninguno peor 3%; cuatro/cinco años,
tres/cinco fases, exclusión anual y mediana 2/8 positivas. H5 ratio <=1,01.
Calibración ECE<=5 pp, sesgo abs<=3 pp en observado y extremos e IC95
dentro de ±5 pp. H2–H4 potencia conjunta >=80%. No certificar si falta una
condición; límite superior favorable IC99 < margen implica cierre práctico.
2020–24 reutilizado, sin carácter confirmatorio. Aunque se conserven cinco
contrastes según protocolo, L/G no pueden promoverse tras potencia
interna insuficiente de L. No realizar ajustes de rescate. R19.6 dictamen
independiente autorizado después de recibir el informe y sellar evidencia.
