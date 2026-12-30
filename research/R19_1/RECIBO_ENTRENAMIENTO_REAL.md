# R19.1 — Recibo de entrenamiento real

29-12-2026 Colombia. Manuel autorizó explícitamente R19.1 tras aprobar preflight. Fuente: transcripción aportada, SHA-256 `dc2066cbd84101c750c639d6b699973526730305e62ffa53911e5702a4fe128d`. Paquete y manifiesto OK; siete fuentes reautenticadas, conteos iguales a preflight.

- 24/24 bloques par/año (seis pares × cuatro años 2016–2019), cinco cuantiles por bloque, 120 ajustes según flujo congelado. EURUSD no se reajusta. 206,36 s suma tiempos de bloques, no tiempo total.
- Todos los 24 max_train_end estrictamente anteriores al embargo; 48/48 controles de inferencia de prefijo por PRE1/PRE2 PASS; 0 pronósticos crudos negativos.
- 31.290 emisiones nuevas PRE1 (5.215 por par), 31.290 emisiones de sensibilidad PRE2 de las mismas seis réplicas. Cada PRE contiene 68 filas con cruces de cuantiles crudos (0,2173%); corrección prevista en código por máximo con cero y ordenación, conservando crudos. Recuento por PRE: GBPUSD 3, USDJPY 25, USDCAD 3, AUDUSD 32, NZDUSD 1, USDCHF 4.
- La consola vuelve al prompt sin error y anuncia `/mnt/c/Estrategia SVM Quant/Datos/R19_1_resultados_20261229_210152/informe_R19_1.json`. Según código, el cierre normal verifica 120 ajustes y guarda emisiones_OOF.csv.gz y desenlaces_OOF.csv.gz con sus hashes. **Falta recibir y cotejar el JSON final**: no se afirma haber leído su status INTERNAL_OOF_COMPLETE ni verificado los hashes de salidas. Incluido B0 congelado se esperan 36505 filas PRE1, 34925 etiquetas observadas, sujetos a verificación de artefactos.

Dictamen provisional: ejecución de ajustes reportada satisfactoria; no implica capacidad predictiva, calibración ni selección. Solicitar informe_R19_1.json original para cierre y custodia antes de preparación R19.2 sin refit. PRE2 de B0 EURUSD fijo sigue no disponible; no suplirlo con refit. Mantener faltantes, universo y preregistro; sin acceso a 2025–26, sin evaluación exterior 2020–24, dirección ni backtesting. Reloj provisional.
