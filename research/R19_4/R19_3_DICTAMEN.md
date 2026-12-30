# R19.3 — dictamen interno

Ejecución autorizada en WSL, resultado INTERNAL_SELECTOR_COMPLETE. Informe
`/mnt/c/Estrategia SVM Quant/Datos/R19_3_resultados_20261229_213316/informe_R19_3.json`,
SHA-256 b572efecffc751ead4f4e346128983e11f1187df1ab907dbd7cc47ec8a5a00ba.
Huellas de selección fab004cd11b1708425137cd063cdff155c6959d5b487bd87be7e0f3efeddb183
y contrastes bbe02abb0c8411bea6e9c5638f092ccdd39292d076ecb4e051573010608b46df.
Informe recibido y cotejado con la versión congelada, CSV individuales no
recibidos; R19.4 los verifica en Ubuntu. 3910 aperturas, 26168 desenlaces
de 27370 posibles, 1202 faltantes (976 USDJPY). Cero ajustes de modelos.
No se evaluó 2020–24 ni accedió a 2025–26.

| Contraste | Punto observado | IC99 observado, 4 semanas | Punto desfavorable | Potencia observada |
|---|---:|---:|---:|---:|
| H1 (reducción relativa media Brier seis nuevos) | 5,635% | [4,436; 6,871]% | -26,320% | 46,41% |
| H2 L vs ATR_DIST | -0,052 pp | [-0,953; 0,790] pp | -1,202 pp | 99,94% |
| H3 L vs FREQ252 | +1,683 pp | [0,244; 3,168] pp | -1,841 pp | 90,78% |
| H4 L vs FIJO | +2,810 pp | [0,951; 4,802] pp | -0,716 pp | 48,37% |

IC99 cota adversa H1 [-36,807;-18,337]%, H2 [-2,248;-0,230] pp,
H3 [-3,542;-0,151] pp, H4 [-2,567;1,167] pp. Potencia conjunta H2–H4
48,235% observada y 34% adversa. H2 cota favorable límite superior
+2,116 pp, por lo que no cumple regla de cierre práctico en bloque
principal. H1 seis pares favorables en observado, insuficiente bajo
faltantes y potencia. Ningún contraste promovido. La coincidencia de
L y ATR es 3278/3910 (83,84%); 85 discordancias positivas vs 87 negativas,
86 no resueltas. No alterar universo ni umbrales.

Selección por objetivo 10: 3761/3771 (99,73%); 20: 3435/3737 (91,92%);
30: 2611/3731 (69,98%); 40: 1683/3700 (45,49%) casos observados.
P40 ganador: 210 desconocidos, tasa sobre agenda entre 43,04% y 48,41%.
Sesgo +3,127 pp (margen máximo 3), extremo superior +5,550 pp,
ECE 3,127 pp (pasa máximo 5), IC95 sesgo observado [1,809;4,420] pp,
extremo superior [4,233;6,879] pp. Sin certificación de calibración.
Regla secundaria p>=0,70: 952 alertas (24,35% cobertura), 909 observadas,
734 aciertos, precisión 80,75% observada y [77,10;81,62]% sobre alertas.
Sensibilidad observada 43,61%; 949 aciertos observados omitidos.
No comparar directamente precisión con ATR por diferencia de cobertura
2,148 pp > 2 pp. Londres–NY 577/770 (74,94%) observados, Tokio
224/633 (35,39%) con 149 sin desenlace. GBPUSD concentra 2587/3910.
Variable secundaria: 3129/3734 (83,80%) observados; 3910 programados,
cota [80,03;84,53]%. Objetivo es rango BID completo, no trayectoria,
dirección, ni rentabilidad. No usar estos descriptivos para escoger pares
o fases. H1–H4 exploratorias, sin promoción por criterios congelados.

Manuel autoriza documentación y preparación R19.4. Modelo G interno
y H5 como está prerregistrado, limitado a exploración; no modifica ni
rescata L. G solo es elegible para promoción si L supera las condiciones
externas y G también supera H5. Reservar autorización de entrenamiento
real y evaluación exterior por separado.
