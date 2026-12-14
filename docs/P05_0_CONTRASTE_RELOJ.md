# P05.0 — Contraste focalizado de fuente y reloj

El propietario indicó que recuerda JForex, sin certeza sobre el origen. Autorizó continuar el contraste y entrenar si procede; la puerta temporal permanece abierta. No se declara confirmado proveedor, zona, sello ni recepción.

## Referencias
- JForex API JFTimeZone: https://www.dukascopy.com/client/javadoc3/com/dukascopy/api/JFTimeZone.html — EET UTC+2 / UTC+3.
- JForex history bars: https://wiki.dukascopy.com/en/development/strategy-api/historical-data/history-bars/ — consulta de barras e inicio de periodo.
- Exportación oficial: https://www.dukascopy.com/swiss/english/marketwatch/historical/
- Endpoint y formato M1 BI5 como documentación de terceros: https://github.com/Nosvemos/dukascopy-go/blob/main/pkg/dukascopy/bi5.go y https://github.com/xxvw/Dukascopy-DL/blob/main/config.py. No equivale a especificación oficial de formato.

## Experimento registrado
Nueve días hábiles fijados antes del contraste (2016-03-14, 03-28, 10-31, 11-07; 2024-01-08, 03-11, 07-08, 10-28, 11-04). Descargar solamente EURUSD M1 BID diario de esos días por HTTPS, conservar metadatos de URL, hash y tamaño; evaluar 06:00–20:00 UTC exclusivo. Comparar OHLC exacto en unidades de 0.1 pip, con diez hipótesis: EET europeo, UTC, UTC+2 fijo, UTC+3 fijo y EET con DST estadounidense, cada uno con sello inicio/cierre. Contar comparables, coincidencias, discrepancias, ausencias e inválidos por día y total. Si la fuente externa falla, no inferir discrepancia de precios. No optimizar más desfases después de ver resultados.

Inspeccionar además las 470 ventanas de 120 minutos previas de lunes Tokio; identificar el minuto exacto cuando sólo falta uno y no hay inválidos. Contrastar con T−121 y horario estándar NY. El script utiliza exactamente los 198495104 bytes del prefijo auditado P01, verifica SHA-256 antes de interpretar y no lee la reserva. No modifica derivados. Resultados locales: resumen.json y lunes_tokio.csv; no incluye OHLC ni volumen. 

## Estado
Módulo caracterizacion/contrastar_reloj.py y cuatro pruebas sintéticas publicados. Descarga y contraste real pendientes de ejecución local. La coincidencia temporal de OHLC no certifica hora efectiva de recepción al corte T−1; sin evidencia de recepción, requiere ratificar estudio idealizado o autorizar captura prospectiva separada. No se entrena, no se simula ni se accede a 2025–2026.
