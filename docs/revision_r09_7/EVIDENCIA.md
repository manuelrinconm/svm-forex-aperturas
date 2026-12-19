# Evidencia y reproducción · EUR/USD hasta R09.7

[Dictamen completo](INFORME.md) · [Auditoría ejecutable](evidencia/auditar.py) · [Salida agregada de referencia](evidencia/resultados.txt)

## Qué se puede reproducir

1. **Recalculado con los insumos originales.** Reconstrucción M1, concordancia con la agenda, etiquetas, anclas ATR, alineación temporal, paridad de contexto, agregación de tensores y referencias, controles lineales, métricas por pronóstico de R07, comparación de pérdidas, cinco pliegues logísticos por objetivo, primer alcance y su descomposición.
2. **Extraído de los registros.** Las tablas R09.5–R09.7 de este anexo se extrajeron de la última comparación acumulada de cada ejecución. El historial LSTM k2 y k3 figura en la transcripción de la sesión. Los scripts revisados describen las arquitecturas. No se dispone de los pronósticos neuronales por fila, de los pesos finales ni de varias semillas para identificar la variación del entrenamiento.
3. **Documental.** La síntesis de R01–R04, las comparaciones anteriores de V3.1, las ablaciones R05/R06 y el antecedente R08 provienen de sus expedientes. Esta auditoría no reentrenó los árboles ni las redes y tampoco repitió la evaluación temporal de R08.

## R09.7 · tabla acumulada al finalizar

Cada fila corresponde a 1.301 fases de 2024. Los valores se conservan con el redondeo y el punto decimal de la salida original. La cobertura es la fracción con error absoluto de hasta diez pips. Las cuatro variantes TR aparecen junto con el promedio y las referencias heredadas. Los NA de épocas y parámetros heredados no se interpretan como cero.

| Modelo | MAE | RMSE | R² | AUC P80 | AP P80 | Cobertura | Sesgo |
|---|---:|---:|---:|---:|---:|---:|---:|
| `ENS_hibrido` | 7.7540 | 13.9667 | 0.2944 | 0.7605 | 0.3740 | 0.7794 | -3.0551 |
| `ENS_temporal` | 7.7691 | 13.8133 | 0.3098 | 0.7480 | 0.3788 | 0.7863 | -2.1851 |
| `GRU_M15_M30_H1` | 7.7754 | 13.9118 | 0.2999 | 0.7613 | 0.3894 | 0.7840 | -2.9038 |
| `LSTM_H` | 7.8123 | 14.0307 | 0.2879 | 0.7613 | 0.3618 | 0.7771 | -3.1819 |
| `TCN_H` | 7.8171 | 13.9197 | 0.2991 | 0.7525 | 0.3657 | 0.7817 | -2.4868 |
| `LSTM_k1` | 7.8181 | 13.8970 | 0.3014 | 0.7456 | 0.3569 | 0.7717 | -2.5561 |
| `GRU_H` | 7.8191 | 14.0839 | 0.2825 | 0.7630 | 0.3685 | 0.7771 | -3.4966 |
| `GRU` | 7.8243 | 13.9266 | 0.2984 | 0.7425 | 0.3719 | 0.7817 | -2.5243 |
| `GRU_MULTI_C122` | 7.8287 | 13.9334 | 0.2977 | 0.7561 | 0.3720 | 0.7825 | -2.9196 |
| `ENS_transformer` | 7.8309 | 13.7101 | 0.3201 | 0.7517 | 0.3738 | 0.7840 | -1.5580 |
| `MLP_C122` | 7.8337 | 13.9997 | 0.2910 | 0.7558 | 0.3726 | 0.7909 | -2.7123 |
| `GRU_M30` | 7.8464 | 13.9261 | 0.2985 | 0.7486 | 0.3717 | 0.7825 | -2.2844 |
| `ENS_media` | 7.8544 | 13.8680 | 0.3043 | 0.7401 | 0.3742 | 0.7779 | -2.0044 |
| `TR_MULTI_C122` | 7.8582 | 13.8022 | 0.3109 | 0.7523 | 0.3606 | 0.7794 | -1.7552 |
| `TR_M15` | 7.8620 | 13.7832 | 0.3128 | 0.7448 | 0.3688 | 0.7786 | -1.8750 |
| `CatBoost` | 7.8815 | 14.1221 | 0.2786 | 0.7313 | 0.3614 | 0.7894 | -2.8236 |
| `TCN` | 7.9167 | 13.8086 | 0.3103 | 0.7447 | 0.3726 | 0.7802 | -1.4750 |
| `TR_M15_C122` | 7.9263 | 13.6384 | 0.3272 | 0.7579 | 0.3745 | 0.7794 | -1.0135 |
| `GRU_MULTI` | 7.9283 | 13.9443 | 0.2966 | 0.7400 | 0.3605 | 0.7779 | -2.6721 |
| `XGB` | 7.9303 | 14.1781 | 0.2729 | 0.7306 | 0.3614 | 0.7863 | -2.8035 |
| `TR_MULTI` | 7.9334 | 13.8357 | 0.3076 | 0.7376 | 0.3676 | 0.7817 | -1.5884 |
| `XGB_R06` | 7.9565 | 14.2704 | 0.2634 | 0.7265 | 0.3597 | 0.7855 | -2.8645 |
| `GRU_H1` | 7.9827 | 13.8602 | 0.3051 | 0.7474 | 0.3567 | 0.7686 | -1.6276 |
| `GRU_M5_M15` | 7.9840 | 13.8566 | 0.3055 | 0.7397 | 0.3477 | 0.7594 | -1.7809 |
| `GRU_M5` | 8.0105 | 14.1504 | 0.2757 | 0.7302 | 0.3266 | 0.7702 | -2.6382 |
| `BASE_ATR` | 8.2605 | 14.4276 | 0.2471 | 0.7199 | 0.3345 | 0.7494 | -2.0590 |

## Registro de selección del Transformer

Tiempo por variante sumado a partir de las duraciones redondeadas de las épocas de selección en CPU. Excluye reajuste, carga, validaciones técnicas y generación de tablas. Estos tiempos dependen del equipo.

| Variante | Parámetros | Épocas ejecutadas | Época escogida | MAE 2023 | Segundos de selección |
|---|---:|---:|---:|---:|---:|
| `TR_M15` | 13777 | 21 | 13 | 9.4789 | 90.0 |
| `TR_M15_C122` | 21505 | 17 | 9 | 9.3354 | 90.7 |
| `TR_MULTI` | 13777 | 21 | 13 | 9.5350 | 195.0 |
| `TR_MULTI_C122` | 21505 | 20 | 12 | 9.3343 | 160.5 |

Total registrado para la selección de las cuatro variantes, 536.2 segundos. Con una sola ejecución por variante no puede estimarse la variación por semilla.

## Diferencias pareadas de MAE en 2024

Cada diferencia es candidato menos referencia en pips. Un valor negativo favorece al candidato. Los registros informan remuestreo de 53 semanas, 2.000 réplicas e intervalos nominales del 95 %. No hay ajuste por comparaciones múltiples. La decisión de arquitectura exige nuevas observaciones.

### R09.5 · 14 contrastes

| Candidato | Referencia | Δ MAE | Inferior | Superior |
|---|---|---:|---:|---:|
| `LSTM_H` | `LSTM_k1` | -0.0059 | -0.1534 | 0.1369 |
| `GRU_H` | `GRU` | -0.0051 | -0.1350 | 0.1180 |
| `TCN_H` | `TCN` | -0.0996 | -0.2464 | 0.0345 |
| `LSTM_H` | `MLP_C122` | -0.0214 | -0.0971 | 0.0517 |
| `GRU_H` | `MLP_C122` | -0.0146 | -0.1149 | 0.0829 |
| `TCN_H` | `MLP_C122` | -0.0166 | -0.1272 | 0.0871 |
| `MLP_C122` | `XGB` | -0.0966 | -0.2109 | 0.0248 |
| `MLP_C122` | `CatBoost` | -0.0478 | -0.1541 | 0.0636 |
| `ENS_hibrido` | `MLP_C122` | -0.0797 | -0.1600 | -0.0019 |
| `ENS_hibrido` | `ENS_temporal` | -0.0151 | -0.1337 | 0.0981 |
| `ENS_hibrido` | `ENS_media` | -0.1005 | -0.2181 | 0.0143 |
| `LSTM_H` | `ENS_media` | -0.0422 | -0.1696 | 0.0803 |
| `GRU_H` | `ENS_media` | -0.0353 | -0.1777 | 0.1079 |
| `TCN_H` | `ENS_media` | -0.0373 | -0.1586 | 0.0848 |

### R09.6 · 10 contrastes

| Candidato | Referencia | Δ MAE | Inferior | Superior |
|---|---|---:|---:|---:|
| `GRU_M5` | `GRU` | 0.1862 | 0.0530 | 0.3277 |
| `GRU_M30` | `GRU` | 0.0221 | -0.0720 | 0.1181 |
| `GRU_H1` | `GRU` | 0.1584 | 0.0635 | 0.2506 |
| `GRU_M5_M15` | `GRU` | 0.1597 | 0.0509 | 0.2661 |
| `GRU_M15_M30_H1` | `GRU` | -0.0489 | -0.1327 | 0.0336 |
| `GRU_MULTI` | `GRU` | 0.1041 | 0.0149 | 0.2005 |
| `GRU_MULTI_C122` | `GRU_H` | 0.0096 | -0.0697 | 0.0829 |
| `GRU_MULTI_C122` | `GRU_MULTI` | -0.0996 | -0.2034 | -0.0082 |
| `GRU_MULTI_C122` | `ENS_hibrido` | 0.0747 | 0.0210 | 0.1275 |
| `GRU_MULTI` | `ENS_temporal` | 0.1592 | 0.0675 | 0.2537 |

### R09.7 · 13 contrastes

| Candidato | Referencia | Δ MAE | Inferior | Superior |
|---|---|---:|---:|---:|
| `TR_M15` | `GRU` | 0.0378 | -0.0740 | 0.1525 |
| `TR_M15` | `LSTM_k1` | 0.0439 | -0.0721 | 0.1671 |
| `TR_M15_C122` | `GRU_H` | 0.1072 | -0.0581 | 0.2825 |
| `TR_M15_C122` | `MLP_C122` | 0.0926 | -0.0425 | 0.2322 |
| `TR_MULTI` | `GRU_M15_M30_H1` | 0.1580 | 0.0347 | 0.2855 |
| `TR_MULTI` | `TR_M15` | 0.0713 | -0.0015 | 0.1422 |
| `TR_MULTI_C122` | `TR_MULTI` | -0.0752 | -0.1732 | 0.0203 |
| `TR_MULTI_C122` | `TR_M15_C122` | -0.0681 | -0.1588 | 0.0133 |
| `TR_MULTI_C122` | `GRU_H` | 0.0391 | -0.0869 | 0.1696 |
| `TR_MULTI_C122` | `ENS_hibrido` | 0.1042 | -0.0014 | 0.2181 |
| `ENS_transformer` | `ENS_hibrido` | 0.0769 | -0.0464 | 0.2020 |
| `ENS_transformer` | `ENS_temporal` | 0.0618 | -0.0081 | 0.1268 |
| `ENS_transformer` | `ENS_media` | -0.0236 | -0.1143 | 0.0752 |

## Reproducir los controles sin tocar la reserva

Usar un entorno aislado. Se ejecutó con Python 3.12.16, NumPy 2.3.5, pandas 2.2.3 y scikit-learn 1.8.0. Se necesita la base de zonas horarias con Europe/Helsinki. Desde el directorio de este anexo, indicar como argumento el directorio que contiene una copia única de cada uno de los once paquetes o archivos de la tabla de insumos requeridos. Los subdirectorios están permitidos. No descomprimir los paquetes ni ejecutar con `-O`. El directorio de datos es privado.

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -u evidencia/auditar.py /ruta/a/insumos > replica.txt
diff -u -Z evidencia/resultados.txt replica.txt
```

La salida satisfactoria termina con la confirmación de los controles 2016–2024. Los espacios de las tablas y los últimos decimales pueden cambiar entre entornos. Las aserciones comprueban hashes y paridad con tolerancias en el código. Una diferencia sustancial debe investigarse antes de interpretar las métricas. Los paquetes de datos, sesiones de terminal y pesos permanecen fuera del repositorio.

- `raw` y `labels` leen los nueve CSV, reconstruyen extremos en ticks y verifican la agenda entregada. `threshold`, `first_hit` y `test_hit` comprueban el umbral discreto y el orden de llegada. Si la apertura del minuto resuelve el orden se aprovecha. Con orden indeterminado se devuelven las cotas (0, 1).
- `atr`, `tensors` y `ranges` reconstruyen referencias e inspeccionan los prefijos históricos. El ZIP M15 original mezcla años. El análisis de objetivos queda limitado a las 11.237 filas históricas y a las series anteriores al corte. Para leer NPZ es posible descomprimir en memoria el miembro completo antes de recortar los arreglos. No se aislaron físicamente los bytes posteriores. Se requiere separar físicamente cualquier reserva futura. R08 no es insumo de este programa.
- `compare` comprueba las 84 filas de siete métricas R07. `blocks` usa semilla 19067 y 5.000 muestras circulares de semanas de lunes a domingo dentro del año. Conserva todas las fases de un bloque y pondera por observación. El horizonte condicional se evalúa con los alcances de semanas observadas. Se mantiene el año fijo y no se reajusta el modelo en cada réplica.
- `matched` usa las 62 columnas del conjunto original de una fase. La tubería ajusta StandardScaler y regresión logística con C = 0,2, máximo de 1.000 iteraciones y semilla 42 en cada prefijo. Los diagnósticos de ambos lados se emiten a toda la población. El filtrado posterior por alcance sirve únicamente para análisis condicional.
- En la salida, M80 es magnitud alta, Q60 es buena V3.1, G es el paso del veto previo, UP significa dominancia alcista y POST indica adversidad posterior positiva. ANY es alcance limpio seguro por algún lado, UP_T y DN_T distinguen el lado, OPT es la cota posible. En los intervalos se imprime primero la estimación, luego límite inferior y superior.

## Insumos requeridos

Se registra SHA-256 de cada fichero tal como se recibió, con identificadores independientes de la ruta local. La huella demuestra identidad entre copias. No prueba por sí sola la fecha de congelación.

| Archivo | SHA-256 |
|---|---|
| `EURUSD_M1_2016_2018.zip` | `e506c56b0e84bc74c5ff8f72556f9bbeb832cd2f9dd5f0c4277a287bd6354f40` |
| `EURUSD_M1_2019(1).csv` | `e3b9783108e39807de1cc4a329853730200f1456b98e82eacd4323cbe805442a` |
| `EURUSD_M1_2020_2024.zip` | `a69c85b90b1a20d0e4cade0818a5ce6fa98400f95786ded89009adb8202be28a` |
| `V31_definicion_consolidada_validacion_2016_2024.zip` | `4795e3c0d81858f654b7971ff06a42f11dc3bac0b7fc7f49df818b985ec31884` |
| `V31_etapa1_predictibilidad_magnitud.zip` | `ce72096006900d2d4883566093fe25438d826f60d329fdfbfeba52478a376e71` |
| `V31_etapa2_predictibilidad_adversidad_previa.zip` | `d9b2875f00803fc763bcd00d7e0fdad2e9deb152a75c51dfb3efa4884571be6e` |
| `R05_XGBoost_amplitud_sesiones_2016_2024.zip` | `a39541e76c5124648b807fd5a20c09f9d83aa3b3e812a5ec08282683ae1f1f4a` |
| `R06_XGBoost_caracteristicas_amplitud_2016_2024.zip` | `48d64e895bcbec3cd5c08e06a9dbc8cd5651863aace08eec3e86b83db915d590` |
| `R07_comparacion_modelos_amplitud_2016_2024.zip` | `5b36c69844b4f66f8fe449ed51467d99d3b4c3351ee8feab31032edb47c8ee55` |
| `R09_1_tensores_M15_2016_2026.zip` | `f7fa3b3ed0d4dc7f489fba08238a12f6f2e6e8269f30cb45d4b224e702a86c32` |
| `R09_6_multitemporal_2016_2024.zip` | `4f0486980a727fb381b923d16c6435f242b2f1fe4425bec5cb2eb1458c3be990` |

## Evidencia complementaria

Los tres registros de texto corresponden, en orden, a R09.5, R09.6 y R09.7. Los programas del piloto y de varias escalas constan también en sus paquetes de tensores. El control de R08 se limita a documentar su evaluación previa.

| Archivo | SHA-256 |
|---|---|
| `V31_fases_completas_2016_2024.zip` | `5603ab14c374d016839f16b6dc6ec9fe825c13ef38ff7f027f13486053f371d4` |
| `V31_penalizacion_adversa_posterior.zip` | `a517bc6aea35d21a69f534a4b3cbeaada441f920f9be09ee799010336cb395f8` |
| `XGBoost_V31_umbral60_walkforward_2016_2024.zip` | `727a1a338dd0ae1817d8d5a874572d40c3b3569012720d2e4b6bed9b5224c390` |
| `XGBoost_V31_ocho_caracteristicas_ablacion.zip` | `cd26e9af12b8211ca522b56cf15d081829202a88db7d336a612313988e08ebfb` |
| `R01_comparacion_sesiones_maestras_rangos_2016_2024.zip` | `641f5bb0aec025e5bf7415144cc3a2d51a75da8de6889f548eada7cd5648366c` |
| `R02_XGBoost_magnitud_ruptura_2016_2024.zip` | `7a32c0e35825c251f6fa8eb39997df64366608ba07752698394be16557266015` |
| `R03_XGBoost_volatilidad_percentiles_2016_2024.zip` | `e77a06fb247dba7f550f0e1fe3bd5adcdcb6f566dbc2e5a108d7bd10eb850ad0` |
| `R04_XGBoost_volatilidad_recorrido_adversidad_2016_2024.zip` | `5199a29b3ab42037b653620b8c4edb87723cbdc9e87bca6bf2880e840eeaa63c` |
| `R08_validacion_independiente_2025_2026.zip` | `328616f2f111bbf13f7f9ea843d5bad62f59eb43c0a63fcec719d12a757c6e0f` |
| `entrenar_gru_tcn.py` | `37eaca0d4217ce83102f5cd0f9550e97fc80f3ea75838fb61d0c24216ae9b05f` |
| `entrenar_hibridos.py` | `4959f6a0387f94bf8c047bdbfa8a288366a18099a8ad9f9a1c39cea902338e34` |
| `entrenar_transformer.py` | `d43b9a0239646a33647a39b0e5748fd970aedd1bb3e0b034c56fd640e26a5a3c` |
| `Texto pegado(2).txt` | `0990cef27ebbef3c66675ee48f2ca6f4e2d7465fbc9a4c837d5ba90a618cc68c` |
| `Texto pegado(3).txt` | `7e6dfed98a5a26f8da1b3eb8a6bd826796c127aecc553fa5fe9bc1c2ddbebc05` |
| `Texto pegado(4).txt` | `b64c1cecf6f00fc66a37589c7f2a5292d77a77519fde99513e54ca3e9dab5262` |

[Volver a las conclusiones](INFORME.md)
