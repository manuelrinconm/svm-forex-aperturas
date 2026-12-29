# R18.3 — dictamen primario a partir de consola WSL

Fecha de registro: 28-12-2026 Colombia. Ejecución autorizada por Manuel; manifiesto y ZIP OK, INPUTS_VERIFIED 6449 B0 intacto, X=122, sklearn 1.8.0. Nueve cortes 2016–24, 18 ajustes de 300 árboles, 18/18 prefijos PASS. Suma del tiempo de ajustes/predicciones registrado 1783.62 s (no tiempo total). No reproducidos independientemente los NPZ ni el entrenamiento. Pendiente informe agregado completo.

**NO_PROMOTE_UNDERPOWERED**. Reducción Brier medio frente a B0_DIST +0,346214%.

| Bloque semanas | IC95 % | IC98,333 % |
|---|---|---|
|4 (primario)|[-0,239038; +0,913530]|[-0,361912; +1,043773]|
|2|[-0,274660; +0,953962]|[-0,412141; +1,104965]|
|8|[-0,197485; +0,883217]|[-0,310680; +0,995498]|

El límite inferior ajustado incluye cero; LS de bloque primario supera 1%, por lo que NO se declara CLOSE_BELOW_PRACTICAL. Potencia interna 2017–19, 3883 observaciones tras embargo, 10.000 réplicas, MDE80 1,095602%, potencia aproximada 72,99% para 1% y 100% para 3% bajo supuestos condicionales; no confirmatorio. No elevar potencia mediante exploración adicional de 2020–24 ni abrir 2025–26.

Gates 9/13: fallan reducción ≥1%, LI ajustado positivo, ≥4/5 años y ≥3/5 fases. PASS: Brier mejor ATR_DIST/FREQ252, no deterioro individual Brier30/40, CRPS guard, sin cruces, ninguna fase peor >3%, signo bloques y leave-one-year-out. Selección interna QRF60 en 2020–24; no superioridad demostrada respecto a B0_DIST. No promover ni reajustar candidato.

6449 archivo y común, 25 adicionales con etiqueta, 6525 elegibles, 51 sin etiqueta, ninguna fase programada exterior no elegible. LOCAL252 en todas. C122 congelado. No dirección/backtest, 2025–26 reservados; 2020–24 retrospectivo.

Informe WSL: /mnt/c/Estrategia SVM Quant/Datos/R18_3_resultados_20261228_225703/informe_R18_3.json. Solicitar únicamente JSON agregado para cerrar diagnósticos Brier por umbral, CRPS, calibración y alertas, MAE, RMSE, intervalos, contrastes y estabilidad, hashes y revalidación de bytes. No reejecutar. Tras cierre, síntesis R18.0–3 y decisión de siguiente etapa conforme documento Astra, con autorización separada.
