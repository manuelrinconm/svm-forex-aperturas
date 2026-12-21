# R16.7 — Volatilidad especializada, cierre experimental
Protocolo previo 7addad97112632519b79b11022ce4016104ab9d8. EURUSD BID M1 2016–24, 11237 fases elegibles; 6449 en evaluación walk-forward anual 2020–24, 5150 calibradas 2021–24. No 2025–26. 673358 M5 completas; 2335 jornadas FX >=95% cobertura (17h Nueva York). Ventanas causales 1h/4h/24h y 1/5/22 jornadas. 25 variables especializadas (RV, Parkinson, Garman–Klass, Rogers–Satchell y HAR) más 2 GARCH/EGARCH. Las 24h estrictas tienen 8868/11237 disponibles; no se imputó. Hashes, prueba de prefijo de M5, paridad de calibración y convergencia de 16 ajustes GARCH/EGARCH PASS. Contexto R09 SHA e45778e6c70c51786344efb7f32080eafa725e27795fe846692623dce3b328e4 verificado contra recibo D1. 
## Resultados
| Modelo | Pinball raw | MAE raw (pips) | Pinball calibrado | MAE calibrado (pips) | Cobertura central 80% calibrada |
|---|---:|---:|---:|---:|---:|
| ATR_MOVIL | 3.658654 | 10.001921 | — | — | — |
| HGB_C122 | 3.538243 | 9.662628 | 3.426690 | 9.357526 | 79.4369% |
| VOL_ONLY | 3.603177 | 9.817016 | 3.485742 | 9.516848 | 79.3981% |
| C122_VOL | 3.544630 | 9.663786 | 3.430693 | 9.350443 | 79.3981% |
| C122_VOL_GARCH | 3.546015 | 9.685586 | 3.424936 | 9.353324 | 79.7476% |
Tres de trece contrastes pasan (dos contra ATR móvil, guardia IS80 de GARCH); ninguno de tres gates de adopción. C122_VOL_GARCH calibrado mejora solo 0.0512% pinball frente a C122, IC simultáneo de delta [-.014462,.010428], 2/4 años; raw empeora 0.2197%. C122_VOL mejora raw frente ATR móvil 3.1166%, pero empeora frente C122. No adoptar ni retocar el candidato congelado.
## Alcance
La varianza realizada es proxy intrabar M5 close-open, sin gaps; los días válidos no necesariamente consecutivos. HAR usa regresión log-RV con ridge diaria y ventana 1/5/22; GARCH/EGARCH gaussiano de retornos diarios open-close, media cero, implementación propia EGARCH con límites numéricos del log var; no réplica exacta de literatura ni estimación de volatilidad tick. No se comparó cada estimador por separado. El objetivo medido R=A+B no es A/B asimétrica; la etapa R16.8 debe estudiar contexto acumulado y aportar pruebas separadas de magnitud y asimetría. Resultados históricos exploratorios, no validez prospectiva ni rentabilidad.
## Nota técnica
Entrenamientos, calibración y 13 contrastes terminaron y se guardaron antes de error de serialización JSON de int64 en recibo. Se corrigió cast de n y regeneró exclusivamente el recibo de características (sin reentrenar cuantiles ni cambiar métricas). Se conserva log original y log de recuperación. 
## Reproducción
python R16_7/estudiar_volatilidad.py desde workspace con R09_1_tensores, R12_2/tmp, predicciones R09-D1/D2 certificados; se incluyen auxiliares, no fuentes originales. Referencias Corsi (2009), DOI 10.1093/jjfinec/nbp001; Parkinson, Garman–Klass, Rogers–Satchell (estimadores OHLC).
