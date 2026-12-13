# P01 — Inicio de la fase predictiva V2 (13 diciembre 2026)

Estado: implementación preliminar de preparación de datos, pendiente de validación con el CSV local y confirmación del reloj. No es entrenamiento ni aprobación predictiva.

## Decisiones fijadas para esta etapa
- Dictamen de Astra: [conclusiones](revision_v2_1/CONCLUSIONES.md), commit 349bb6f9bc3b30c45cf7221bed735c3013ab4173. V2 continua congelada; V2.1 solo interfaz descriptiva. Sin cambios a las fórmulas ni a resultados anteriores.
- EUR/USD BID OHLC M1, fechas de sesión 2016–2024; reserva 2025–2026 no se lee. Reusar exactamente los 198495104 bytes auditados, SHA-256 77f41f977529ed9636dca7e630cdb4b9d6dd2517710bb0ccdde26f943448ec15. La copia se realiza sin leer bytes posteriores y se elimina antes de publicar.
- Reloj provisional Europe/Helsinki, sello de inicio. README documenta evidencia de 17 reaperturas semanales de 2016 a las 17:00 Nueva York bajo esa interpretación. Esto no certifica el proveedor ni el sello de inicio. Si cambia la convención, detener, auditar y regenerar V2 y P01.
- Para apertura T, instante de predicción T−1 minuto. Las ventanas previas son [T−1−h,T−1), h=30,60,120. El último inicio permitido es T−2. Se excluye la vela T−1. Objetivo [T,T+30). No existe predictor que use T o después.
- Agenda de 7044 eventos esperados (no necesariamente observables). Se registra cada cobertura por separado, no se requiere sesión de nueve horas completa. Elegibilidad común provisional: 120 velas previas y 30 posteriores válidas; las otras coberturas se preservan para evaluar selección y alternativas. No imputar faltantes, no eliminar días festivos de forma retrospectiva. Los duplicados idénticos son una barra, los conflictos o filas ambiguas invalidan el minuto.
- Objetivo V2: reutilizar ventanas del módulo perfiles_sesion en el inicio cero. Guardar desplazamiento absoluto, dos cotas de forma, retroceso absoluto en ambas cotas y signo solo diagnóstico. No predecir la dirección en P01.

## Salidas
cobertura.csv: una fila por evento esperado, ventanas previas/posteriores, fechas UTC y límites. predictores_candidatos.csv: 11 métricas por cada horizonte (neto, absoluto, rango, recorrido, desviación estándar de incrementos, rango medio de vela, eficiencia, fracciones de signo, alternancia y posición del cierre); valores vacíos si ventana incompleta. objetivos_v2.csv: exclusivamente resultados posteriores; no unir como características. manifiesto.json: hashes y conteos; publicación por directorio nuevo tras éxito. No subir resultados individuales a Git.

Se elige esta lista mínima como diagnóstico candidato, no selección científica definitiva. El repositorio ya contiene construir_preapertura.py con F01, F03, F04, F06, F10, F11, F12, F13 y evaluar_preapertura.py con la antigua etiqueta binaria. Reutilizar y auditar esas características cuando proceda, especialmente sus referencias causales, sin trasladar la etiqueta antigua ni entrenar por ahora. Evitar duplicar variables redundantes por defecto. La convención eficiencia cero y posición 0.5 en bloque plano es explícita, no imputación de faltantes.

## Ejecutar en Ubuntu desde raíz del repo
Requiere Python >=3.11, NumPy y tzdata. Primero:
```bash
python -m unittest discover -s tests -p 'test_preparar_aperturas.py' -v
```
Luego:
```bash
python -m caracterizacion.preparar_aperturas \
  --csv '/ruta/datos/EURUSD_BID.csv' \
  --auditoria outputs/caracterizacion/auditoria/resumen_auditoria.json \
  --salida outputs/predictiva/p01
```
No sobrescribir una ejecución. Si el CSV o su auditoría no están disponibles, no se puede validar la cohorte real. No usar otra fuente sin nueva auditoría.

## Puertas antes de entrenar
1. Confirmar reloj documentalmente y revisar evidencia existente.
2. Ejecutar P01 con datos autorizados. Verificar integridad y cobertura por plaza/año; cuantificar exclusión por ventanas previas. Comparar objetivos con apertura_d_pips y cotas del perfil V2 en las claves comunes; deben coincidir (pips exactos, formas tolerancia 1e-12). Reportar altas V2.1 y distribución de pips como análisis separado, sin optimizar.
3. Auditar predictores candidatos y F01–F13 existentes; pruebas de invariancia ante modificaciones posteriores al corte, y criterios de elegibilidad. Preespecificar selección antes de estimar modelos.
4. Definir cortes expansivos 2016–2019 inicial, 2020–2024 retrospectivos por año; agrupar por fecha UTC y purgar intersecciones de intervalos de entrada y etiqueta entre bloques. Baselines medianas fijas y expansivas por plaza, MAE por componente, comparación por bloques emparejados, controlar multiplicidad. No entrenar sin autorización posterior.
5. Mantener reserva cerrada hasta congelar protocolo y autorización separada.

La implementación P01 tiene seis pruebas sintéticas nuevas; su ejecución y la del histórico deben verificarse antes de dar la etapa por completada. No es backtest ni estrategia de operación.