# L11.5 — Piloto ligero de matrices técnicas 15 × 15

17 diciembre 2026. Continúa [L11.4](L11_4_MULTISESION_V3.md). V3 intacta, reserva 2025–2026 cerrada. Ensayo exploratorio local, no confirmatorio.

## Método
15 descriptores simétricos: ATR simple, DX de sumas de DM (no ADX Wilder), distancia RSI Cutler, ROC absoluto en pips, distancia SMA, ancho Bollinger 4σ, Donchian, distancia estocástica al centro, CCI absoluto, media cuerpo/rango, Aroon absoluto, BB/(4ATR), RMS, Choppiness y diferencia SMA mitad/total. 15 periodos 5/10/15/20/30/45/60/90/120/180/240/360/540/1080/1620 velas observadas M1; no minutos civiles garantizados, saltos entre observaciones incluidos, sin imputar. 3 instantáneas por sesión completa (180/360/540 min). También corte 30 min antes de apertura, margen de cierre 1 min. 27.884 matrices con calentamiento suficiente de 27.898 índices candidatos; no todas entran al modelo. 6.957 sesiones completas históricas. 34 controles superados, incluidos tres manifiestos y nueve hashes de caché reconstruidos a partir de fecha local y ticks. Reloj provisional.

Siete representaciones: matriz al corte; cierre de 1/2/3 sesiones de misma plaza; trayectoria de 1/3 sesiones (media, desviación y pendiente de 3 instantáneas); última completa de cualquier plaza. Transformación log1p, StandardScaler y PCA 16 componentes ajustados sólo con entrenamiento, recorte z ±5; Ridge alpha40 residual sobre Media20 más calendario. 35 ajustes PCA/Ridge en cinco folds expansivos 2020–2024, 3574 sesiones de soporte común (entrenamiento inicial 2023). Reutiliza predicciones geometría20 de L11.4, no reentrena ese modelo. Cuatro mezclas 50/50 y control 50/50 geometría20-Media20 añadido como diagnóstico post hoc. 14 configuraciones incluyendo referencias. 500 bootstrap semanales pareados estratificados por año, IC95% nominal sin corrección múltiple. Alta Q según etiqueta del piloto previo. Sin CNN/LSTM ni búsqueda de parámetros.

## Resultados
| Modelo | MAE | AP |
|---|---:|---:|
| Media20 |20.83251|.35904|
| Geometría20 |20.66889|.38507|
| Matriz al corte |20.79884|.36156|
| Cierre 1 |20.82113|.34909|
| Cierre 2 |20.82946|.35317|
| Cierre 3 |20.86637|.35045|
| Trayectoria 1 |20.81067|.35553|
| Trayectoria 3 |20.87097|.35081|
| Cierre cualquier plaza |20.79389|.35805|
| Mezcla geometría y corte |20.64407|.37527|
| Mezcla geometría y trayectoria 1 |20.63514|.37397|
| Control geometría y Media20 |20.67288|.37661|

Mezcla trayectoria1 vs geometría: delta MAE -.03375 IC [-.12371,.06649]. Vs control contracción: delta MAE -.03774 [-.09224,.02075], delta AP -.00264 [-.01266,.00720]. No evidencia robusta incremental; geometría20 conserva mejor AP. PCA16 explica 74–75% varianza cierre/corte únicos, 38% en trayectorias de tres sesiones: compresión más fuerte de estas últimas, comparación no agota alternativas. No concluir que toda matriz técnica sea inútil. No se probó resolución M1 completa, CNN, LSTM ni periodos civiles estrictos.

## Custodia y continuidad
Paquete local L11_5_matrices_preliminar_2016_2024.zip SHA256 81dc1f7b6fa3cfe16fe8da7e157911ba7c812fb0ddea6b13c170e3c93ec7594f. Incluye código, ejemplo de matriz, predicciones, resultados, custodia, controles, versiones y SHA256SUMS. Insumos L11_piloto (cachés anuales), C03_cierre_integrado, L11_4_multisesion. Ejecutar experimento.py /ruta/insumos, control_contraccion.py, bootstrap.py con BLAS a un hilo. Evidencias completas permanecen locales, no CI ni cambios productivos.

Siguiente recomendado: piloto focalizado a 15/30 min y representación temporal compacta por instante; separar memoria reciente y multisesión, comparar contra geometría20 y control de contracción. No reoptimizar V3 ni abrir reserva.
