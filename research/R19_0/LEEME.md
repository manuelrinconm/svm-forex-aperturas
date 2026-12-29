# R19.0 — Auditoría de los siete pares

**Autorización de Manuel, 29-12-2026:** iniciar R19.0, documentar el protocolo y preparar el paquete de auditoría para Ubuntu. Cero ajustes autorizados. El prerregistro original se conserva byte a byte (su estado «propuesta pendiente» y sus permisos históricos se contextualizan mediante esta acta de autorización). El informe original se conserva con la huella que figura en el prerregistro. La copia en la Biblioteca contiene una actualización incremental de metadatos y mantiene intactos los bytes originales.

## Estado y alcance
- Rama científica `research/caracterizacion-sesiones`. Base revisada `8620debf9cb9e18a599d1ab0c277cf793f5af025`.
- Implementación R19.0 preparada. Solo autopruebas artificiales realizadas; auditoría del panel real pendiente en WSL. El código reutiliza **sin modificación** las rutinas R18 de etiquetas, ATR y 122 variables. C122 R17 y B0 PRE quedan congelados.
- Fuente única: 19 particiones anuales autenticadas 2006–2024 de A4P. No abrir CSV originales que mezclan años; no leer 2025–2026. Sin volumen, ticks, backtesting, investigación direccional, ajustes ni predicciones nuevas.
- Siete pares, precios BID M1. USDJPY en milésimas de precio y los otros en cienmilésimas, equivalentes a décimas de pip. Validación de rejilla, OHLC, ausencia íntegra por vela, UTC, duplicados y huecos. Dos columnas ASK de AUDUSD se leen **solo** para reconciliar el antecedente de cruces de apertura/cierre del manifiesto, sin filtrarlos por resultado ni incorporarlos a características. 
- Referencia EURUSD: hash y paridad de 24.262 fases, 2.959.964 valores originales, matriz PRE1 completa con 24.785 filas, PRE2 FIX01 y B0 OOF ya existente. Para los seis pares comunes con R18.0 se coteja también la máscara completa de ventanas de 60 minutos. 
- Censo de fuentes causales de cada fila: fin de agregados, referencia de 40/252, última etiqueta resuelta, ancla de ATR y ausencia de etiqueta incompleta. Pruebas de prefijo en cambios de año 2007/08/10, cambios DST marzo/octubre/noviembre de 2020, huecos y fin de semana. Perturbación explícita del futuro en el corte del 9 de marzo de 2020 para ambas demoras, con variación comprobada de etiqueta pero invariancia causal de las entradas. La paridad de predicciones nuevas y la calibración quedan para etapas posteriores autorizadas.
- Criterios de disponibilidad PRE1: mínimo 90% de siete elegibles simultáneos en **cada año** 2020–2024 y 80% en **cada fase** agregada de esos años. Denominador: todas las aperturas programadas. PRE2, solo sensibilidad técnica. No confundir elegibilidad y observación futura; no seleccionar pares después de ver resultados.

## Uso en Ubuntu (WSL)

Descargar el ZIP a Downloads, cotejar SHA-256 externa, extraer a una carpeta nueva y ejecutar (el asistente entrega el bloque completo con huella):
```bash
bash "$offline/ejecutar_R19_0.sh" "/mnt/c/Estrategia SVM Quant/Datos" "$HOME/.venvs/svm-aperturas-r14/bin/python" R19.0_AUDIT_AUTHORIZED
```
El lanzador verifica cada archivo del paquete, ejecuta las pruebas que no utilizan datos de mercado y abre exclusivamente los insumos autenticados que ya existen. Utiliza archivos temporales binarios en el sistema Linux (aprox. 2 GB más margen); procesa un par por vez. Puede durar varios minutos; muestra progreso anual y por par. Conservar terminal y espacio suficiente. No modifica las fuentes.

## Salidas
- `informe_R19_0.json`: estados, inventario, controles, huellas, cobertura por año/fase/duración, pruebas de prefijo, versiones y dictamen técnico.
- `agenda_R19_0.csv.gz`: 173.495 claves de par y fase previstas, estado previo separado de etiqueta observada.
- `PRE_<PAR>.npz`: matrices locales PRE1/PRE2, 122 columnas por instante y estado de disponibilidad; no son predicciones.
- `AUDIT_PASS_PROVISIONAL`: integridad, paridad, causalidad estructural, controles muestrales y cobertura aceptados con reloj provisional. Revisión necesaria antes de solicitar autorización para R19.1.
- `BLOCKED_CONTROL` o `BLOCKED_COVERAGE`: detener y analizar el informe, no entrenar ni alterar criterios.
- El nombre del directorio de salida aparece en la consola. Compartir primero la salida textual y, para cierre científico, el JSON de informe. No subir matrices individuales ni datos de mercado a GitHub.

R19.1–R19.7 conservan hipótesis y criterios del prerregistro aprobado. Cada nuevo experimento requiere autorización. Ausencia de certificación independiente del reloj, semántica M1 y latencia permanece explícita. 2020–24 es retrospectivo, no confirmatorio.
