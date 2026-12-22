# R17.0-A2 — Dictamen de ejecución integral y preflight temporal A3

Fecha: 2026-12-21 (Colombia). Evidencia: salida íntegra de terminal WSL aportada por Manuel, que muestra SHA del script OK, 10/10 pruebas PASS, 14/14 FULL_SCAN_INSPECTED y FULL_SCAN_COMPLETE. El asistente no ejecutó escaneo sobre los archivos crudos de WSL, ni ha recibido aún el JSON detallado. Informe local: `/home/manuel/auditoria_forex/R17_0/escaneo_A2_20261221_190928/informe_A2.json`. Código exacto `5ad8c3552f2f7ffe903e3f0378233aede7aaeef6`, SHA256 `d02f822e58173b95a654f8c0d4919ecb06477d861a7a4eb71172d98ac5fb5476`, protocolo [A2](R17_0_A2_ESCANEO_INTEGRAL.md).

## Conciliación observada

| Archivo | Registros | OHLCV únicos | OHLC ambiguo | Sólo volumen ambiguo |
|---|---:|---:|---:|---:|
| AUDUSD ASK | 7852085 | 7852048 | 37 | 0 |
| AUDUSD BID | 7852089 | 7852045 | 44 | 0 |
| EURUSD ASK | 7852075 | 7852019 | 56 | 0 |
| EURUSD BID | 7852078 | 7852047 | 31 | 0 |
| GBPUSD ASK | 7852093 | 7851779 | 312 | 2 |
| GBPUSD BID | 7852098 | 7851897 | 201 | 0 |
| NZDUSD ASK | 7852102 | 7852102 | 0 | 0 |
| NZDUSD BID | 7852106 | 7852106 | 0 | 0 |
| USDCAD ASK | 7852112 | 7851554 | 550 | 8 |
| USDCAD BID | 7852115 | 7851568 | 543 | 4 |
| USDCHF ASK | 7852119 | 7851581 | 538 | 0 |
| USDCHF BID | 7852125 | 7851641 | 484 | 0 |
| USDJPY ASK | 7852128 | 7813558 | 38566 | 4 |
| USDJPY BID | 7852131 | 7811820 | 40306 | 5 |
| Total | 109929456 | 109847765 | 81668 | 23 |

OHLCV únicos 99.9256877974544%; cuarentena total 81691 (0.0743122025456%). USDJPY 78881 cuarentena (38570 ASK, 40311 BID), 96.56% de cuarentena total. A diferencia de A1, el escaneo descubre ambigüedades en seis pares; NZDUSD 0. No se reportan timestamp inválido/fuera de rango, gramática no soportada, fila sobredimensionada ni candidato inválido. La salida FULL_SCAN_INSPECTED implica que el código comprobó SHA original y conciliación de filas, bytes, estados, años y timestamps por archivo. No prueba validez financiera, calendario, UTC, cobertura, ausencia de repetición ni sincronización. Los 23 de volumen ambiguo siguen en cuarentena conservadora; una eventual admisión de OHLC sin volumen requiere una decisión explícita y una columna de calidad. No resolver ambiguos con suposiciones, no imputar, no eliminar originales. A2 PASS técnico acotado; CERTIFICATION = NOT_CERTIFIED.

## R17.0-A3 — Validación temporal: evidencia documental y bloqueos

Documentación oficial revisada el 2026-12-21, enlaces:
- [JFTimeZone](https://www.dukascopy.com/client/javadoc3/com/dukascopy/api/JFTimeZone.html): EET estándar UTC+2 y verano UTC+3; ejemplos de agregaciones >=2h. No prueba que el exportador M1 de esta instalación use el mismo calendario concreto.
- [Preferencias JForex4](https://wiki.dukascopy.com/en/manuals/jforex4-desktop/preferences): distinguir zona de visualización (Time Zone) y zona del inicio del día (Day Start Time), esta última afecta barras largas; hay diferencias de transición EE.UU./Europa.
- [Formación de Velas](https://wiki.dukascopy.com/es/manuals/jforex4-desktop/trading-sessions-logic): describe enfoques históricos de agregación con EET y corrección por DST de EE.UU., y enfoque actual de sesiones por instrumento. Esto impide dar por confirmada una regla IANA genérica (Europe/Helsinki) para el exportador sin cotejo; la lógica de velas diarias no demuestra semántica de timestamps M1.
- [IHistory](https://www.dukascopy.com/client/javadoc3/com/dukascopy/api/IHistory.html): métodos de historia referidos a inicio de barra; no autentican por sí solos la semántica del CSV exportado.

A3 no ejecutado. Siguiente paso exacto: recibir **informe_A2.json** completo (metadata/diagnósticos, sin precios), verificar todos los checks, hashes, estados por año, primeras/últimas fechas, repeticiones locales, retrocesos y huecos por archivo. Contrastar candidatos: offset fijo +2, EET civil con DST europeo (ejemplo Europe/Helsinki), offset +2/+3 siguiendo DST de Nueva York; distinguir timestamp de apertura vs cierre. Preespecificar comparación con referencias UTC independientes y OHLC idénticos, invierno/verano y semanas de desfase EU/US, incluyendo periodo temprano y tardío; no usar 2025–26 para nada excepto integridad técnica. Preferir referencia UTC existente con linaje y convención verificados. Si no existe, solicitar autorización para exportaciones **pequeñas de control** en GMT/UTC desde JForex, no reemplazo/redescarga de biblioteca; verificar identidad y precisión OHLC comparables. Coincidencia con series C03 antiguas que ya usaron una misma hipótesis EET no es evidencia independiente de zona. No elegir una hipótesis sólo por cobertura o por rendimiento de un modelo. Si no se distingue con evidencia suficiente, mantener UTC_UNRESOLVED. No iniciar A4 sin gate temporal y política para duplicados/gaps/quarantena.

## Transferencia de informe
```bash
cp -n "$HOME/auditoria_forex/R17_0/escaneo_A2_20261221_190928/informe_A2.json" "/mnt/c/Users/manue/Downloads/informe_A2_20261221_190928.json"
```
Adjuntar únicamente JSON, no CSV originales ni índices de cuarentena. Sin gasto, entrenamiento ni backtest. Mantener GEOM_R50 congelado, B1/B independiente. No modificar svm-forex-quant S00–S06.
