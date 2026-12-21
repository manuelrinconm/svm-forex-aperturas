# R16.6-A — Auditoría y extracción causal BID/ASK
Estado: preparado, pruebas sintéticas PASS; ejecución real Ubuntu pendiente. No resultados de predictibilidad todavía.

Fuentes Dukascopy EURUSD M1 BID y ASK 2016–2024; no se evalúa 2025–26. BID reproduce recibos normalizados certificados y cuarentena previa; ASK usa gramática C03, reloj EET/start como hipótesis y recibos propios; correspondencia temporal exacta, sin imputación ni asumir simultaneidad de los OHLC. Si el reloj o formato difiere no inferir corrección automáticamente. Diferenciales de apertura y cierre son proxies, no spread ejecutable.

Mantener universo R09 (11237 fases históricas), sesiones exclusivas y traslapes; horizontes diagnósticos 0/5/15/30/60 min estrictamente anteriores al cierre; pre60, prefijo y últimos 5 min completos únicamente. Variables de nivel, variación y dispersión del diferencial y relaciones firmadas entre diferencial y cuerpos del punto medio. Ventanas con gaps o diferencial negativo no se imputan. Extracción sin etiquetas ni precios originales. Informe anual de sincronización, cobertura y recibos, ZIP para análisis posterior. No cambiar A/B, ni entrenar ahora. Siguiente experimento deberá contrastar incrementalmente BID/ASK contra controles BID y simétrico sobre idéntica muestra, ajuste anual expansivo y bloques temporales.

Script auditar_bid_ask.py SHA256 13182017127ac0c493c903b39820eb171035fdb1f1f46debae0b87e1bdcd83c5. Pruebas sintéticas de gramática C03, reflexión, prefijo, ventana incompleta y diferencia negativa PASS; falta ejecución sobre ambas fuentes reales.
