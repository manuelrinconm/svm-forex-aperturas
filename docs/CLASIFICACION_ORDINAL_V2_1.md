# Clasificación ordinal experimental V2.1 — 13 diciembre 2026

## Decisión
Conservar el vector V2 como representación principal: magnitud D en pips, forma relativa U_inf/U_sup y retroceso absoluto en el perfil original. El informe independiente V2 no establece clases naturales; no se afirma haberlas descubierto. Para estudiar una interfaz ordinal se introduce una convención explícita de terciles, sin ponderar ni compensar los ejes. No es la etiqueta definitiva, una nota global ni una regla operativa.

## Método
- Dos objetos separados: apertura desde i=0 y sesión completa (mediana de todos los inicios), cada uno para h=5,10,15,30,60,120. No se clasifica el control de 540 minutos.
- Magnitud d o D y forma u=d/(d+m) con d=0 -> u=0; cotas u_inf con m_sup y u_sup con m_inf. La forma de sesión usa las medianas racionales exactas de V2. Apertura se reconstruye exactamente de los pips de inicio cero. No se incorpora el signo como calidad.
- Rango medio percentil P_D frente a magnitudes de referencia, P_forma_inf contra formas superiores de referencia y P_forma_sup contra formas inferiores. Referencia fija de 2016–2019 por plaza, horizonte y objeto. Se usan fracciones exactas para rangos y cortes.
- Nivel bajo: P < 1/3; medio: 1/3 <= P < 2/3; alto: P >= 2/3, con P en [0,1]. Alta/media/baja si magnitud y toda la banda de forma pertenecen al mismo nivel. Mixta si el nivel de magnitud está fuera del conjunto de niveles posibles de forma. Indeterminada si existe concordancia posible pero la banda cruza niveles. No forzar etiqueta ordinal en las dos últimas. Los terciles son una decisión de diseño ilustrativa y no una frontera empírica natural.
- El significado es relativo a cada plaza y duración; una nota alta no asegura gran movimiento absoluto ni bajo riesgo en pips. Consultar siempre los campos originales del perfil V2.

## Ejecución e integridad
Se ejecutó sobre perfil_v2.csv adjunto, verificado contra SHA-256 del manifiesto: 5b27ad6e62509d66cfafdb447f2991f252fbad09787081c80876414e5419eb76. Se comprobó cohorte y unicidad de 48.986 claves de entrada; se reprodujeron los percentiles de sesión V2 para los seis horizontes (tolerancia 1e-10). Se obtuvieron 83.976 claves únicas (6.998 sesiones x 6 horizontes x 2 objetos). Siete pruebas sintéticas aprobadas en entorno de análisis con importación local. No se ejecutaron CI ni pruebas del repositorio completo en esta revisión. Datos y salidas permanecen fuera de Git. No se abrió reserva 2025–2026 ni se entrenó modelo.
SHA-256 categorias.csv: 913e212c22539a1df8eb02384080123be0fb2b5f04ca0b9e932c949e8e52c352.
Salidas adicionales: frecuencias_anuales.csv, sensibilidad.csv, manifiesto.json. El programa exige directorio nuevo y escribe manifiesto al final; no es publicación atómica (si se interrumpe, usar otro directorio y no aceptar salida sin manifiesto).

## Resultados
A 30 minutos, todos los años:
| objeto | alta | media | baja | mixta | indeterminada |
|---|---:|---:|---:|---:|---:|
| apertura |1860|1427|1914|1641|156|
| sesión |1266|706|1089|3522|415|

Periodo retrospectivo 2020–2024 (3887 por objeto y horizonte):
| h | alta apertura | alta sesión | mixta sesión | indeterminada sesión |
|---:|---:|---:|---:|---:|
|5|569|21|282|3545|
|10|901|397|1595|1580|
|15|931|611|1963|712|
|30|1062|727|2043|199|
|60|1091|817|1860|71|
|120|1067|948|1630|49|

A 30 minutos, apertura alta/media/baja/mixta/indeterminada: 1062/775/1033/935/82. Sesión: 727/365/553/2043/199. De las 1062 aperturas altas, solo 272 (25,61%) coinciden con sesión alta; no son objetivos equivalentes. La proporción alta de apertura varía entre 18,59% (2024) y 34,41% (2022); la de sesión entre 9,62% (2024) y 29,25% (2022). No se interpreta la variación como inestabilidad necesariamente espuria, pues puede reflejar cambios reales.

Sensibilidad a 30 minutos, 2020–2024. Retención del grupo alto original (intersección / altas base) y altas con variante:
| variante | apertura retención | apertura altas | sesión retención | sesión altas |
|---|---:|---:|---:|---:|
| cuartiles P25/P75 |66,67%|708|63,55%|462|
| P40/P60 |100%|1339|100%|927|
| referencia móvil anterior a año |94,35%|1006|90,92%|666|
| excluir un año de referencia, peor retención |88,04%|935|83,49%|607|
La retención del P40/P60 es consecuencia de relajar el criterio, no prueba de robustez. Los cortes cambian considerablemente la población. La referencia móvil conserva la mayoría de altas, pero no prueba validez prospectiva; toda la serie 2016–2024 ha sido explorada.

## Dictamen
No aprobar una clasificación universal alta/media/baja. Conservar V2 multidimensional y utilizar V2.1 solo como consulta ordinal experimental con abstención. No se hizo prueba de existencia de conglomerados naturales; no es necesaria para presentar la consulta. Para una eventual variable objetivo, mantener D/U_inf/U_sup de apertura por separado, con 30 minutos como candidato por continuidad del proyecto, no por optimización. No seleccionar cortes mediante resultados de predicción. Revisión independiente de V2.1 y ratificación del objeto de predicción antes del protocolo predictivo. El reloj/sello sigue pendiente de confirmación. Ninguna conclusión sobre probabilidad de éxito, rentabilidad o ejecución.

## Reproducción
Python >=3.11 sin dependencias externas:
```bash
python3 -m unittest discover -s tests -p 'test_clasificar_calidad_v2.py' -v
python3 -m caracterizacion.clasificar_calidad_v2 --perfil outputs/caracterizacion/calificacion_v2/perfil_v2.csv --manifiesto outputs/caracterizacion/calificacion_v2/manifiesto_v2.json --salida outputs/caracterizacion/clasificacion_v2_1
```
