# Caracterización descriptiva de sesiones EUR/USD M1

Pregunta: ¿Cómo se comportan las sesiones del EUR/USD?

## Alcance y reproducibilidad

- BID, exclusivamente OHLC y reloj. 2016–2024. Reserva 2025–2026 intacta.
- Tokio 09–18, Londres 08–17, Nueva York 08–17 locales. Cierres convencionales, no oficiales. Zona de origen EET/EEST y sello de inicio según auditoría, pendientes de confirmación del proveedor.
- Reutilizar auditoría completa; comprobar SHA-256 del mismo prefijo y coincidencia exacta de las sesiones completas. No imputar. Solapamientos no son observaciones independientes.
- Unidad: fecha y sesión. Las 46 sesiones incompletas permanecen en el informe de auditoría. No asignarles características de trayectorias completas.

## Diez dimensiones

1. Magnitud: rango H−L, cierre−apertura, excursiones alcista y bajista desde apertura.
2. Dirección: conservar signo del cierre, signo de mayor excursión, pendiente OLS de niveles sobre minutos y signo de diferencia entre permanencias. La concordancia de los cuatro signos se informa descriptivamente; si no concuerdan, mixta/indeterminada. No equivale a una tendencia demostrada ni mide su intensidad por sí sola. Balance de excursiones y eficiencia son variables continuas.
3. Velocidad: desplazamiento absoluto/tiempo, excursiones/minuto de su primera vela extrema y velocidades de tramos. El minuto extremo es el final de la vela correspondiente, no el instante intraminuto del extremo.
4. Duración: minutos hasta extremos y duración de tramos entre extremos de cierres.
5. Excursión contraria: menor excursión respecto a la mayor, ambas desde apertura; cociente en porcentaje. En empate, dirección dominante y cociente no definidos. Conservar ambas excursiones y la secuencia de extremos, incluyendo empate intraminuto.
6. Retrocesos internos: desde máximos previos en cierres, tanto en orientación alcista como bajista; profundidad máxima, episodios, duración y recuperación. Los episodios abiertos se censuran.
7. Eficiencia: desplazamiento absoluto/recorrido entre cierres; alternativa con distancia mínima compatible OHLC (cota superior de eficiencia real). Denominador cero: ausente.
8. Permanencia: proporción de los 540 cierres arriba, abajo o igual a apertura; no tiempo exacto intraminuto.
9. Estructura: cruces entre cierres de signo opuesto ignorando ceros, extremos y giros de cambio direccional por cierres. Escalas exploratorias 1, 2, 4, 8 y 16 pips. Los tramos inicial y final tienen etiquetas de frontera y censura. Inicio/fin de extremo retrospectivos, distintos del minuto de confirmación.
10. Distribución temporal: perfil por hora relativa y ventanas móviles de 5, 10, 15, 30, 60 y 120 min (desplazamiento absoluto máximo/mediano). Son resoluciones de observación, no duraciones óptimas ni condiciones de calidad.

## Salidas

- sesiones_caracterizadas.csv: una fila por sesión completa.
- movimientos.csv: tramos por escala y sesión, no independientes. Para describir tramos interiores completos, filtrar estado=confirmado. Los giros confirmados y las fronteras se conservan.
- perfil_horario.csv: cuantiles por plaza y hora relativa.
- resumen_caracterizacion.json: distribuciones por sesión, año y total, categorías y conteos de movimientos.

No se construye índice de calidad, no se ajustan pesos, no se predice, no se simulan órdenes. El análisis conjunto de distribuciones pips–tiempo–retroceso y la estabilidad de patrones se hará sobre las salidas; no se presupone la existencia de umbrales naturales.
