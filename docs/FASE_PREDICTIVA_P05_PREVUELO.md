# P05 — Prevuelo temporal y cohortes (14 diciembre 2026)

Referencia científica: docs/revision_predictiva_p04/HOJA_DE_RUTA.md y PROTOCOLO_PREDICTIVO.md, commit 78837679f583f16e1eddcf2cd1eb6d923f5bb14b. El propietario autorizó continuar y entrenar si es necesario en conversación del 14 diciembre; autorización condicionada a satisfacer las puertas científicas, sin permiso para reserva, operaciones ni backtesting. No se realizó ajuste alguno.

## P05.0 — estado de evidencia
- Fuente histórica: EURUSD_1 Min_Bid_2016.01.01_2026.12.08.csv, cabecera Time (EET),Open,High,Low,Close,Volume. Lado BID declarado; identidad y versión exactas del exportador pendientes.
- Reloj Europe/Helsinki y sello de inicio: hipótesis conservada, respaldada parcialmente por las 17 reaperturas documentadas en README; no certificado.
- Documentación de Dukascopy como pista, no atribución del archivo: https://wiki.dukascopy.com/en/manuals/jforex4-desktop/preferences/ y https://wiki.dukascopy.com/en/manuals/jforex4-desktop/trading-sessions-logic/. La configuración de zona y comienzo de día no son necesariamente la misma; no extrapolar las reglas actuales a una exportación no identificada.
- Recuento directo de P01: 161 lunes de Tokio con 119 válidos, un ausente y cero inválidos en pre120. Los 161 corresponden al horario estándar de Nueva York (reglas DST estadounidenses desde 2007). Si reapertura dominical fuera a las 17:00 NY, en invierno sería 22:00 UTC, mientras el primer minuto exigido por pre120 es domingo 21:59 UTC. Hipótesis coherente, no prueba del minuto realmente ausente. La tabla agregada no identifica el minuto. Pre60 tiene 467/470 lunes completos y puntuables.
- Disponibilidad efectiva de la vela T−2 al corte T−1: no demostrada. OHLC agregado no contiene hora de recepción. Requerir evidencia del proveedor y/o registro prospectivo autorizado; si no existe, ratificar explícitamente un ensayo retrospectivo idealizado y distinguirlo de disponibilidad operacional.
- Próximo paso: obtener nombre del proveedor y modalidad de exportación, preferentemente captura/configuración original; tramitar inspección focalizada del prefijo autorizado de 198495104 bytes para identificar minutos ausentes y cambios horarios, sin abrir reserva. Si cambia reloj/sello, regenerar derivados versionados. P05.0 no cerrada.

## P05.1 — avance provisional
Recuento de cobertura P01 y P03B fijados en c36d82f003c9cdbfef264e93e00f83880e13c795 y ddaa0dc4ebc01a98751bb80325c9354fbedb1a70. Unión exacta de 7044 claves por fecha local/plaza/apertura UTC; no se accedió al histórico bruto. [Evidencia](../research/predictiva/p05/preflight_cohortes.json).
| Horizonte | Disponibilidad previa teórica | Puntuables con etiqueta |
|---|---:|---:|
| 30 | 7020 | 7014 |
| 60 | 7019 | 7013 |
| 120 | 6848 | 6842 |
| 121 | 6848 | 6842 |

Coincide con Astra para 30/60/120. La disponibilidad previa es cobertura histórica, no prueba de recepción. Cuatro columnas propuestas: A30 (pre30_rango_vela_medio_pips), R (ln((A30+0.1)/(A60+0.1))), E30 (pre30_eficiencia), X30 (abs(2*pre30_posicion_cierre-1)). No usar elegible retrospectivo, etiqueta ni signo como X. Cohorte base 60 evita 171 exclusiones de la intersección 120 y objetivo. Recuentos por año de pliegues propuestos en JSON; son antes de purga y comprobación de madurez. Pendientes matriz final, prueba de intervalos, protocolo ratificado y potencia.

## Puerta
P05.0 abierta por proveedor/sello/recepción; P05.1 adelantada sólo en recuentos; P05.2 y P05.3 pendientes. No entrenamiento. Reserva 2025–26 intacta. No se han modificado algoritmos ni resultados previos.
