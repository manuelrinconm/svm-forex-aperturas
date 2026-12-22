# R17.1 — Dictamen NO ADOPTAR y R17.2 — protocolo de pares individuales

Fecha 21-12-2026 Colombia. Fuente: terminal WSL aportada por Manuel en Texto pegado(10).txt; informe local `/mnt/c/Estrategia SVM Quant/Datos/R17_1_resultados_20261221_223635/informe_R17_1.json`; JSON agregado como fichero aún no recibido. Estado EXPLORATORY_COMPLETE. SHA A4P 31b11fa923c5814efd700dc85bddb250b6d639ca839672288cfb31aaa0e720d0, referencia y código idénticos al prerregistro R17.1. NumPy 2.3.5, pandas 2.2.3, sklearn 1.8.0. Paridad de OHLC BID entero y timestamps de fase: 11.237/11.237 coincidencias (2016–2024, por año completas); confirma compatibilidad exacta en universo histórico de fases, no resolución UTC independiente ni fuera de cohorte. 25.170/25.264 evaluaciones comunes OOF 2020–24; 94 faltantes, cobertura mínima por año/h 99.4108%. No datos 2025–26, no nueva validación independiente.

## R17.1 resultado primario
Reducción relativa Brier conjunto futuro desde C, %; negativo indica mayor error. IC simultáneos Bonferroni 8 de la familia original.

| h (min) | n | vs GEOM_R50 | IC | vs OWN | IC |
|--:|--:|--:|--:|--:|--:|
|5|6424|-0.0483879|[-0.129234,0.0189983]|-0.0257089|[-0.0867083,0.00591664]|
|15|6427|-0.00650678|[-0.100614,0.0885591]|+0.00023486|[-0.0291191,0.0306959]|
|30|6428|-0.0746993|[-0.189643,0.00722565]|-0.00260281|[-0.0453047,0.0427066]|
|60|5891|-0.0641345|[-0.180655,0.0558329]|-0.0624552|[-0.177526,0.0515691]|

0/8 contrastes, 0/4 horizontes, todos IC abarcan 0, todos límites superiores <0.09% (<1% práctico). Años favorables vs GEOM 2/3/0/2 de cinco, vs OWN 3/2/2/2. GEOM_R50 conserva menor Brier conjunto futuro que OWN y USD_FACTOR en los cuatro h. Resultado NO ADOPTAR del factor promedio exactamente como fue evaluado, no imposibilidad general de información de otros pares. No ajustar el candidato post hoc. Paridad y cobertura no equivalen a validación financiera. R16.14-B1/B y GEOM_R50 intactos; A3.1 aplazada, A4 certificada no aprobada.

## R17.2 — hipótesis separada, preregistro antes de resultados
Motivación: el promedio de seis retornos puede cancelar señales idiosincráticas o dar peso a componentes no informativos. Como establecía el plan tentativo de experimentos por par, probar exactamente seis alternativas simples por separado, no búsqueda de ventanas/modelos. Añadir UNO de los retornos signados de GBPUSD, AUDUSD, NZDUSD, USDCAD, USDCHF, USDJPY (mismo `t-2` y `t-32` min y signos +++--- de R17.1) a las 3 variables de OWN. No otras señales (no spread, volumen, tick, 2006–15 ni 2025–26). Se conserva la definición de endpoint, modelo logístico, escalado exclusivo de entrenamiento, cohortes, embargo cronológico, proyección de escenarios GEOM_R50, cuatro horizontes y años. Muestra estrictamente común a todos: las 25.170 emisiones R17.1, exigir los seis pares presentes aunque se use sólo uno, para evitar selección por cobertura. Verificar SHA del código R17.1, A4P y referencia, informe previo, paridad fase completa, exactas coberturas y conteos de ajuste, Brier de GEOM/OWN/USD_FACTOR <=1e-12 respecto terminal R17.1, antes de ajustar ningún candidato. Cualquier discrepancia bloquea, no cambiar datos/métrica por rendimiento.

Familia nueva exploratoria 48 contrastes predefinidos = 6 pares x 4 h x 2 referencias (GEOM_R50, OWN) sobre Brier conjunto futuro desde C a igual distancia, cuatro estados y objetivos iguales 10/20/30/40 pips; promedio por fase/h. Comparación emparejada, reducción relativa 1-media(L_cand)/media(L_ref). Bootstrap circular de semanas lunes UTC, 8 sem, 50.000 réplicas, semilla 172, mismos índices para todos los 12 contrastes de cada h; Bonferroni bilateral 95% familiar de 48 (percentiles 0.0520833% y 99.9479167%). Gate por par/h: ambos contrastes estimación >=1%, LI simultáneo >0, 5/5 años favorables por ref, cobertura anual común >=95%. Intervalo indefinible INCONCLUSIVE_INTERVAL. Reportar todos, no promover selección retrospectiva. Final Brier desde O y orientación binaria sólo diagnósticos. Si no supera ningún gate, no combinar automáticamente señales ni ajustar hiperparámetros; cerrar este conjunto de hipótesis y discutir una ruta distinta antes de más pruebas. Si positivo, candidato exploratorio para confirmación independiente, GEOM_R50 congelado. Familia separada de otras exploratorias sobre el mismo histórico, no afirmar significación global independiente. No operar ni concluir rentabilidad.

## Implementación
Código `research/R17_2/pares.py` commit 27a82f904691fb42aa1c29984cad7fe969f8ca2b, SHA256 9f5cf8d0bd8dc673debac2b4dbd4831f5b7506a9b4cb18605119d7eaa4a9ae13. 4/4 tests sintéticos PASS (paridad retardo/signos/factor, bootstrap compartido, gate, muestra/entrenamiento) y ensayo extremo a extremo de seis candidatos con datos sintéticos y bootstrap 50k PASS. Código remoto exacto cotejado. R17.2 NOT_RUN real. Importa copia exacta R17.1; no modifica código histórico. Reutilizar NPZ de Descargas, panel A4P existente y reporte R17.1; ninguna descarga nueva.

```bash
work="$HOME/auditoria_forex/R17_0"
repo="$HOME/proyectos/svm-forex-aperturas"
datos="/mnt/c/Estrategia SVM Quant/Datos"
py="$HOME/.venvs/svm-aperturas-r14/bin/python"
[ -x "$py" ] || py=python3
git -C "$repo" fetch origin research/caracterizacion-sesiones &&
git -C "$repo" show 27a82f904691fb42aa1c29984cad7fe969f8ca2b:research/R17_2/pares.py > "$work/pares_R17_2.py" &&
printf '%s\n' "9f5cf8d0bd8dc673debac2b4dbd4831f5b7506a9b4cb18605119d7eaa4a9ae13  $work/pares_R17_2.py" | sha256sum -c - &&
"$py" "$work/pares_R17_2.py" --self-test &&
"$py" "$work/pares_R17_2.py" \
  --panel "$datos/R17_PANEL_PROVISIONAL_20261221_215111" \
  --reference "/mnt/c/Users/manue/Downloads/R17_1_referencia_GEOM_R50.npz" \
  --prior-report "$datos/R17_1_resultados_20261221_223635/informe_R17_1.json" \
  --out "$datos/R17_2_resultados_$(date +%Y%m%d_%H%M%S)" --execute
```

Manuel autoriza el ensayo ejecutando --execute. Devolver terminal e informe JSON agregado para revisar IC y cobertura. No publicar cotizaciones ni resultados por fila. Sin cambios en S00–S06.
