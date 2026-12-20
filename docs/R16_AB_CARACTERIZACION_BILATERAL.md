# Caracterización bilateral A/B de fase completa
20-12-2026. Solicitud de Manuel: medir ambas excursiones máximas de toda la fase desde la apertura original, sin sustituirla por el precio a 5/15/30/60 min. A = (máximo high − apertura)/0.0001; B = (apertura − mínimo low)/0.0001 en EURUSD BID. Ambas magnitudes no negativas. R=A+B. Cierre no sustituye extremos. Sin reglas de adversidad, orden ni filtros de magnitud.
Reextracción sobre caché M1 certificada (t.npy SHA 9dd882f161d57119ec5c7db84a53c0fe9e4dbafa32f5de220980a5f65d1460dd; b.npy SHA 1d30a917e3864821963cbbefc346f3666fbc34eb0323abdc1134ed29a9b480dd), limitada a 3.367.239 registros hasta 2024. Calendario fases.csv SHA 8067be042ae8f26fa9940c30a924296d2801887b8402b120449b624eedd83101. Continuidad M1 por fase y paridad completa A/B/R/cierre neto con R10.1 PASS. Universo 11.637 fases completas, 11.237 elegibles para predicción; 400 no elegibles conservadas en descripción. No nuevas mediciones 2025–26.
| Fase | n | A media | B media | A P50 | B P50 |
|---|---:|---:|---:|---:|---:|
| TK |2333|15.01|14.85|11.30|11.50|
| TK+LD |2332|13.12|11.99|10.25|8.80|
| LD |2326|13.97|15.94|10.30|11.80|
| LD+NY |2319|24.59|22.92|18.70|17.10|
| NY |2327|14.56|13.57|10.50|9.70|
| Total |11637|16.24|15.85|11.70|11.30|
Dominante A: 5878; B: 5734; empates: 25. Mediana R: 26.9 pips. CSV privado EURUSD_movimientos_A_B_2016_2024.csv SHA 971a31045f91c7a6fbe30447c47e535a89b112a185c7c607df133f0cb15dace9; no datos individuales al repositorio. Contiene extremos, apertura, cierre, UTC y duración. Es una reextracción descriptiva de R10.1, no un nuevo resultado predictivo. Siguiente: estudiar predictibilidad del par final A,B; actualización dinámica conserva apertura original y extremos ya realizados. No backtest, entrenamiento ni cambio de candidato congelado.
