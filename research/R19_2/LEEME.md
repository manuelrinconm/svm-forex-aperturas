# R19.2 · Distribuciones internas de amplitud

Preparación autorizada por Manuel. La ejecución histórica requiere permiso separado. Este paquete conserva el prerregistro R19 y usa las rutinas de autenticación de R19.1. No llama a funciones de entrenamiento. La copia de r19_1.py es una dependencia congelada y no debe ejecutarse como programa.

## Verificación en WSL

Usar verificar_R19_2.sh con el directorio Datos y el Python de svm-aperturas-r14. El lanzador verifica SHA-256, ejecuta pruebas sintéticas y llama únicamente a --verify. Requiere Python 3.12 y el entorno anterior (sklearn 1.8.0). El informe y ambos CSV de R19.1 deben permanecer juntos en R19_1_resultados_20261229_210152. Requiere las rutas previas de R19.0, PRE de R18.0 y B0 de R18.1, todas ya autenticadas. Se verifica la identidad de archivos acotados a 2006–2024, sin reabrir panel ni datos originales. Solo entran en el cálculo matrices recortadas hasta 2019.

La verificación exige 36.505 claves únicas, 34.925 etiquetas observadas, paridad de tiempos y etiquetas con R19.0, coherencia entre cuantiles crudos y ordenados y coincidencia exacta con B0 PRE1. Se detiene ante diferencias. El recibo de verificación debe indicar INPUTS_VERIFIED_NO_DISTRIBUTIONS. No sustituir hashes si se produce un error. No genera probabilidades históricas.

## Método congelado

Tras un permiso distinto, r19_2.py admite --execute en lugar de --verify, con --authorization R19.2_DISTRIBUTIONS_AUTHORIZED y salida nueva. Mantener las mismas cuatro fuentes. Se guardan estimaciones internas 2016–2019, con 2016 para arranque y diagnóstico agregado 2017–2019. Objetivo primario de 40 pips de rango BID intrafase, adicionales 10, 20, 30. No hay dirección, operaciones ni acceso a la reserva.

Para cada par, se incorporan exclusivamente etiquetas completas cuyo fin sea anterior o igual al corte, usando la mediana OOF de la emisión original. L multiplica la mediana actual, con suelo 0,1 pip, por cocientes históricos R/max(P50,0.1). Con 100 antecedentes o más en cada una de las cinco fases se usan los últimos 252 de la fase actual o todos si hay menos. En caso contrario, se usan exactamente los últimos 500 del par si existen. Durante el arranque insuficiente queda constancia de la abstención. Las distribuciones empíricas mantienen masas iguales de observaciones, incluidas las repetidas. El cuantil usa inversa izquierda. p(g) incluye la igualdad. Se exige 1 >= p10 >= p20 >= p30 >= p40 >= 0.

ATR_DIST escala R/ATR anterior por el ATR actual. FREQ252 utiliza rangos anteriores directamente. Ambos usan un máximo de 252 antecedentes elegibles, completos, de igual fase y duración, desde 2006. Se registra sensibilidad con al menos 40 casos. FIJO se congela por fase y año 2017–2019 con tres años anteriores, mínimo 100 resultados comunes, embargo estricto y desempate SHA-256 del prerregistro. Con insuficiencia queda sin candidato. PRE2 repite distribuciones de seis pares con entradas retrasadas y sin ajustes nuevos. No hay pesos B0 originales de EURUSD para repetir PRE2. FIJO solo se calcula en la rama principal. No interpretar PRE2 como comparación de siete pares.

## Controles y salidas

Se registra por emisión tamaño de soporte, número de valores distintos, último fin, huella SHA-256 del vector ordenado float64 little endian con repeticiones, probabilidades y cuantiles de distribución. Para reconstruir el soporte se usan las entradas congeladas y las reglas anteriores. Los cuantiles originales y cruces crudos se conservan en los archivos independientes de R19.1. Filas de arranque sin soporte llevan n=0. La etiqueta actual solo interviene en pérdidas posteriores, guardadas aparte. Se contrastan soportes al truncar y perturbar el futuro en la apertura central elegible de cada año por par y corte. Cualquier fallo bloquea el cierre. La latencia calculada incluye el procesamiento por fila y la pérdida, no certifica latencia de producción.

El informe incluye Brier, sesgo, ECE y bandas [índice, n, media prevista, frecuencia observada] de ancho 0,1, con extremo 1 incluido, además de CRPS. Son diagnósticos por par con observación disponible. No prueban calibración del ganador. R19.3 evaluará selección, dependencia, cotas por faltantes y potencia. No hay aprobación de hipótesis en esta etapa. Reloj provisional. No se ajustan reglas tras ver resultados.
