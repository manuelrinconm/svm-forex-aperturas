# R17.3-C3 resultado y C4A inventario de secuencias (22-12-2026)

## Resultado GAF

Fuente [consola WSL](https://chatgpt.com/library?file_id=libfile_347aa92616048191a39f295d010fd869&account_id=personal) SHA copia recibida `19c155b5c93f27affb6636c924902f63c7faba5ce1f3aeed68e0478b832e4cbb`. SHA script OK, 6/6 tests (incluye PyTorch paridad, ajuste y walk-forward sintético). 6449 fases, 6169 imágenes, 3203 fases válidas, 5632 filas válidas, 25769 determinadas; OOF 2020–24. Salida WSL `/mnt/c/Estrategia SVM Quant/Datos/R17_3_C3_20261222_003936/informe_R17_3_C3.json`, predicciones_GAF_OOF.npz SHA `c03327db17e5097e0c50c3918d4c1703e4947e941f22d966a808cfd4cf1d4423`. No se han recibido NPZ/JSON completos; resultados de consola. Protocolo previo [C3](R17_3_C3_PROTOCOLO_GAF.md).

| Modelo | Brier global fase | Brier dirección fase | Accuracy condicional por fila |
|---|---:|---:|---:|
| Moneda justa | n/a | .250000 | n/a |
| LAST_FACT | .344840 | .253228 | 50.3374% |
| CNN_RAW | .345062 | .254077 | 50.8168% |
| CNN_GAF | .344564 | .253541 | 49.6094% |

GAF primario dirección vs moneda justa reducción −1.416581% IC95% [−2.201718%,−0.638360%]; 0/5 años favorables: −1.328%,−2.428%,−2.559%,−0.144%,−0.417%. Vs CNN_RAW +0.210901% (IC [−.259189%,.704157%]), vs LAST_FACT −0.123685% (IC [−.460720%,.213684%]), vs PHASE_C1 −0.586104%; descriptivos. Brier global GAF vs LAST15_C1 +.286586%, vs CNN_RAW +.144371%, no deterioro global; accuracy global 78.144% por argmax NONE, recall UP/DOWN cero. 1/5 gates, **NO_PASS**; no adoptar esta arquitectura. GASF/GADF conjunto no demuestra dirección, no descarta todas las posibles aplicaciones ni permite elegir umbral mirando test. 

## C4A: secuencias de ventanas superpuestas (sin fit)

Un siguiente contraste ya previsto por Manuel: 1/5/10/15 imágenes consecutivas con stride 1 vela M15. Representación compacta 29×15 filas de características, última imagen 15×15 exactamente igual a B0E; extraer imágenes usando 15 filas consecutivas a partir del historial cerrado (no usar velas desde apertura ni imputar faltantes). Secuencia de k imágenes requiere 14+k velas M15 contiguas, más warmup 5 velas para características. 3h45,4h45,6h,7h15 de contexto nominal. C hasta 15 indica número de imágenes consecutivas completas desde la última hacia atrás; detener ante primera ventana ausente. Las imágenes comparten 14/15 filas, no incrementan el número independiente de oportunidades. Mantener misma fase y etiqueta por objetivo; no transformar imagen en muestra independiente ni dividir fase entre train/test. 

Fuente B0E NPZ exacto `/mnt/c/Estrategia SVM Quant/Datos/R17_3_B0E_20261222_001306/imagenes_RAW15_preapertura.npz` SHA `e134a158574892f4639e669bcafcb630b1d234c9baa457f781521bdab5361782`. Verificar imports ampliar_C122.py y raw15.py exactos, panel A4P 19 particiones, reconstituir misma última imagen float32 (NaN equivalente) para 24262 fases, verificar 23253 disponibles y 6169/6449 OOF, conservar etiquetas sin recalcular ni usar predicciones C122. Inventariar cobertura por secuencia, fase, año, tramo, objetivo/etiqueta. Código `research/R17_3_C4A/inventario_secuencias.py`, commit 70e400fbfad7b340ac17cf6cbdf76813a2d5c78d, SHA `daaab8bcf2a1e726d9e3674b612756393b27d1c01d8f2e461f7df5fb7bab4132`. 3/3 pruebas sintéticas (secuencia, hueco, no imagen), replay local fuente histórica 2016–24 11237/11237 paridad exacta respecto raw15.window, 224391 M15; coberturas 1/5/10/15 =10751/10750/10746/10743, archivo 2020–24 6160/6159/6155/6152. No asimilar a panel ampliado ni entrenar todavía.

Paquete privado [R17_3_C4A_offline.zip](https://chatgpt.com/library?file_id=libfile_7324c9ca214081918ddd7803d5ccafa1&account_id=personal), SHA256 `d6bdb14d17e06d00b071c2ec1a57fe23ea695bb64475d187bd2d14747c0b2017`, 3 scripts exactos y manifest; ejecutar desde nuevo directorio WSL con Python r14 numpy/pandas/scipy/sklearn; verificar hashes y self-test. --panel PANEL --input B0E NPZ --out R17_3_C4A_<fecha> --inventory. Salida informe_R17_3_C4A.json y secuencias_RAW15.npz. Nuevo panel no ejecutado aún. 

Siguiente C4B: fijar comparación de longitudes/arquitectura **antes de ajustar** y evaluar todos los casos con fallback común; prueba preespecificada vs moneda justa y controles con corrección por múltiples longitudes o un contraste primario único. Usar secuencia 15 principal u otra regla fijada sin métricas predictivas; restantes descriptivas. La reutilización 2020–24 en C1–C4 es exploratoria; no afirmar validación independiente de descubrimientos a partir de comparaciones repetidas. Si sigue sin habilidad, cerrar familia de imágenes preapertura original y plantear hipótesis científicamente distinta antes de más características/divisas. No C122/HIST_TRAY en entrenamiento independiente, no acceso 2025–26, A4P provisional, no trading.
