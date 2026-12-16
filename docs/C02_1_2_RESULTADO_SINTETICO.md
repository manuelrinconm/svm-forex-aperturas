# C02.1–C02.2 — Implementación y verificación sintética

Continuidad de C01 ([índice de Astra](caracterizacion_integral_c01/README.md), [plan](caracterizacion_integral_c01/PLAN_PRUEBAS.md)). El propietario pidió continuar. Sólo desarrollo y pruebas sin cotizaciones; no autorización de C03.

## C02.1
- [calendario_c02.py](../caracterizacion/calendario_c02.py), commit 06511009093552b90bdaa60cd77d36a1c49183c6.
- [test_calendario_c02.py](../tests/test_calendario_c02.py), commit 687ef82ab7b7ea268f4d0b1b4f43686e30b559f8.
- [CI aislada 49689390764](https://github.com/manuelrinconm/svm-forex-aperturas/actions/runs/49689390764), job 153058903020, commit ebc52d49d3cf24b34f8a94b9aec4c722101e4852: éxito, 4/4 pruebas T01–T04.
- Python 3.12.16, tzdata 2026.6/IANA 2026f, cuatro huellas TZif fijadas por C01, comprobación SHA-256 del CSV independiente. 1.043 fechas, 3.129 anclas, 6.258 vínculos principales, 5.215 fases, 2.086 intersecciones positivas, 1.043 vacías, 65 días de desfase, 1.335.960 minutos únicos, 353.700 compartidos. Sin intersección triple. Sensibilidad LD16 contrastada en todas las fechas.
- Función pura por fecha: objetos datetime UTC, intervalos físicos únicos (par de extremos), vínculos con función y sujeto, P100 alias, hito no interior y par sin intersección sin clave física. Festivo desconocido. La deduplicación entre escenarios y serialización final se completarán en C02.3. No se amplía el dominio a 2020–2024.

## C02.2
- [medicion_c02.py](../caracterizacion/medicion_c02.py), commit 1d64110add31619761051d43c4bc879f10ef5f5b.
- [test_medicion_c02.py](../tests/test_medicion_c02.py), commit 87f1f4d6747deb6d94e44154102e70f6fdd16de0.
- [CI aislada 49689549770](https://github.com/manuelrinconm/svm-forex-aperturas/actions/runs/49689549770), job 153059426333, commit 66ff9bb4b52e403fc51c0dfd52f8992a3228bb1f: éxito, 6/6 pruebas; enumeración de 8.420 secuencias artificiales y cotejo de 156 casos con ventanas existentes, incluidos 12 de 30 minutos. Python 3.12, NumPy 2.3.5 para contraste heredado.
- Enteros de tick, métricas bilaterales y orientadas por signo del propio horizonte, razones con nulos explicados, episodios con censura, límites int64; sin puntuaciones ni etiquetas. El módulo presupone barras ordenadas, válidas, consecutivas y cobertura completa; no recibe timestamps, por lo que la verificación de tiempo y continuidad corresponde a C02.3. Las cotas no identifican una trayectoria intravela exacta.
- CI general 49689549556 falló por falta del paquete tzdata. Corrección en commit ff73de026e6a0a64a4b680a60b2367fc1948aefd: instalar tzdata==2026.6 en el flujo general, sin alterar requirements-ml.txt ni algoritmos existentes. Reejecución nueva [49689667749](https://github.com/manuelrinconm/svm-forex-aperturas/actions/runs/49689667749): éxito, job 153059833391; suite general 154 pruebas aprobadas, incluyendo las diez nuevas.

## Continuidad
C02.3: esquema tipado, lector acotado por bytes y manifiesto, control de cobertura por intervalo, deduplicación física BASE/LD16, persistencia atómica, pruebas T09–T14 con archivos exclusivamente artificiales y revisión. Después, solicitar permiso C03, prefijo específico 2016–2019 y ratificación del reloj provisional. La huella de 2016–2024 no basta para abrir el piloto. La caracterización anterior de 6.998 sesiones se conserva intacta en research/caracterizacion_integral/2016_2024. No abrir cotizaciones, 2025–2026, P05.5 ni P06.4. Sin entrenamiento, calificación, predicción o backtesting. No se ha reproducido el PDF C01 íntegro; la implementación se basa en los documentos técnicos y pruebas de referencia.
