# R13.2 — Evaluación de características direccionales multitemporales

19 diciembre 2026. Ejecutado conforme al [protocolo registrado](R13_2_PROTOCOLO.md), commit 9daefe816fb6dc8053506482f1bfaf0fb153729d. EUR/USD BID, cinco fases completas independientes, inclusivamente traslapes. 11.237 muestras elegibles y 6.449 evaluaciones cronológicas 2020–24 (cinco ajustes expansivos). Se preservan 2025–26, los pesos congelados de R12 y la definición de adversidad contra la apertura.

## Construcción y control

245 atributos nuevos, 49 por temporalidad M5, M15, M30, H1 y H4, agrupados en momentum, tendencia, posición/estructura, morfología y volatilidad. Se suman a R13.1 y C122 (control amplio, que contiene algunos descriptores direccionales). 26 modelos/referencias diagnósticos. La fecha de fin de cualquier barra seleccionada es menor o igual a la apertura. No se rellenan barras faltantes. EMA y cálculos tipo Wilder se inicializan con medias; los retornos de ROC son sumas de desplazamientos firmados de barras observadas, divididas por ATR y raíz de la longitud, usando Open si falta continuidad con la anterior. RSI centrado en cero, MACD normalizado ATR. ADX y DI sobre secuencia observada con movimiento direccional cero en discontinuidades. Los indicadores de precio pueden conservar niveles de barras anteriores a huecos, con antigüedad y huecos explícitos. No son una réplica de una plataforma específica. H4 UTC puede ser antiguo en la apertura (máximo observado 4.560 minutos). Cobertura media de indicadores nuevos de M5 99,99%; H4 97,29%, mínimo H4 50,67%. Las correlaciones indefinidas por varianza nula o falta de valores se guardan NaN y no cuentan como signo coincidente.

Pruebas sintéticas PASS: reconstrucción de prefijo, inversión alcista/bajista de indicadores firmados, intercambio de DI, exclusión de barra incompleta. Paridad de las cinco métricas R13.1 hasta 1e-10 PASS. Preprocesamiento aprendido solo con pasado. No es prueba del tiempo de latencia real ni certidumbre externa sobre la convención del reloj. El estudio no genera operaciones.

## Asociaciones descriptivas más estables

Pearson centrado dentro de cada fase, orden por efecto en 2016–19. La dirección de estas asociaciones se repite los cinco años de evaluación.

| Característica | r desarrollo | r evaluación |
|---|---:|---:|
| M5 eficiencia firmada de cinco barras | −0,0656 | −0,0381 |
| M5 balance de cuerpos de cinco barras | −0,0624 | −0,0409 |
| M5 posición Donchian10 | −0,0607 | −0,0523 |
| M5 retorno de tres barras relativo al ATR | −0,0570 | −0,0405 |
| M5 distancia a EMA10 | −0,0474 | −0,0530 |
| M5 posición Bollinger20 | −0,0435 | −0,0465 |
| M5 retorno de seis barras relativo al ATR | −0,0433 | −0,0465 |

La hipótesis de reversión local de R13.1 se mantiene descriptivamente. Las correlaciones son débiles, redundantes y examinadas entre 245 variables. No establecen causalidad ni significancia corregida, y no demuestran mejora predictiva incremental. No hay evidencia favorable de sumar todas las temporalidades.

## Pronóstico puntual

A=(U−D)/(U+D), MSE/MAE sobre A sin unidad. Para los pips se utiliza la misma R50 RAW de D1 para todos, U_pred=R50(1+A_pred)/2, D_pred=R50(1−A_pred)/2. Son diagnósticos puntuales, no cuantiles marginales de SIM_R50.

| Modelo | MSE A | Acierto signo | AUC | MAE medio U/D pips |
|---|---:|---:|---:|---:|
| Simetría A=0 |0,392585|50,00%*|0,5000|10,024811|
| Ridge R13.1 |0,390742|52,89%|0,5359|10,001633|
| Ridge control C122 + volatilidad + R13.1 |0,397124|52,05%|0,5278|10,054464|
| Ridge completo |0,405306|51,34%|0,5172|10,117301|
| HGB control |0,396056|51,46%|0,5181|10,040241|
| HGB completo |0,395355|51,69%|0,5221|10,038111|

*50% asignado a la abstención simétrica al puntuar signo. Acierto excluye empates del observado. El mejor piloto sigue siendo R13.1. Ridge completo deteriora MSE frente a R13.1 en 0,014563 (IC99 [0,009016, 0,021026]) y frente a control en 0,008181 [0,004759, 0,011483]. HGB completo vs HGB control ΔMSE −0,000701 [−0,003015, 0,001744], no concluyente. HGB completo no supera la simetría en métricas agregadas. Los cinco contrastes principales corregidos al 99% no proporcionan evidencia de superioridad de los modelos ampliados. No adoptar cambios.

Ablación de familias y temporalidades: ninguna adición individual al control Ridge disminuye MSE agregado. Los nueve experimentos de quitar una familia o temporalidad reducen puntualmente MSE respecto al modelo completo; dos intervalos incluyen cero. La mejora al quitar posición/estructura, morfología o H4 es descriptivamente mayor; esto no prueba que esas familias carezcan de señal en modelos compactos. Añadir solo M30 es el deterioro menor; Δ MSE +0,000145, IC95 nominal [−0,001394, +0,001695]. Los IC de ablación son exploratorios. La complejidad y redundancia son hipótesis explicativas; no se probó otro nivel de regularización y no se generaliza el fracaso a todos los modelos ni a otros pares.

## Dictamen

R13.2 no aporta un nuevo candidato direccional fiable. Conservamos R13.1 como piloto descriptivo y SIM_R50 como referencia probabilística vigente. No utilizar 2025–26 para rescatar resultados. Recomendación R13.3: estudiar por separado intensidad |A| y lado dominante; introducir una ponderación asimétrica de las parejas históricas de SIM_R50, preservando amplitud y dependencia. Contrastar un control de calendario y una familia compacta de señales firmadas con regularización fuerte, preespecificada; medir pinball bilateral y Brier por lado, no solo exactitud del signo. La selección posterior a este análisis será exploratoria hasta una evaluación con datos nuevos.

## Reproducción

Desde el directorio que contiene R09_1_tensores, R10_1, R09_distribucion, R13_1 y la reconstrucción certificada R12_2/tmp/t.npy y b.npy:

```bash
python R13_2/probar_indicadores.py
python -u R13_2/estudiar_direccion.py --root . --out R13_2/resultados
```

Las matrices M1 y los pesos no se incluyen. Son entradas de los laboratorios anteriores. Los CSV contienen únicamente métricas agregadas y diagnóstico de indicadores.
