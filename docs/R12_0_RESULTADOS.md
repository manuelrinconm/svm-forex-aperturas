# R12.0 — Congelación de referencia
19 diciembre 2026. Protocolo previo 07dd936a1634d2ef1b39247cd2552c4f737fb08f.
R11.5 réplica confirmada; sin adoptar adaptativos. Reconstrucción 2024 desde 9936 fases 2016–23 y comparación 1301 fases del histórico local.
|Paridad|Error absoluto máximo|
|---|---:|
|D1|7.1054e-15|
|D2|1.4211e-14|
|SIM_R50|9.7145e-17|
|C11_cond|0.0000e+0|
|FACT_SIM|8.6736e-17|
|HIST|0.0000e+0|
|C11|8.3267e-17|
Todas PASS con tolerancia 1e-8. Ajuste final 11237 elegibles 2016–24, corte 2025-01-01 UTC. HGB_C122 5 regresores y HGB_C11 un clasificador. Prueba serialización y predicción PASS. Estado inicial: bilateral 2236 filas, calibración residual 1260, ranking 1260. El historial de ranking conserva scores de referencia y secundarios anteriores, no autoriza promover secundarios. 
Entorno referencia sklearn 1.8.0, NumPy 2.3.5, pandas 2.2.3, joblib 1.5.3; Ubuntu usa versiones diferentes, reconstruir con mismas fuentes locales; comparar predicciones en su entorno, no exigir igualdad descriptiva entre plataformas. 
SHA256 script 32052b11744a48c33baa37bd375bce6e72834e4b6ce9a123550c9962882e1aaf.
SHA256 state 075e2dd88171db7623684554c0c52afecbca001544c38fe363e4b4846c16ab74; SHA256 pesos 783b236a40a541b570c90b13cebefa9098983af35f9bf03b37e4b4d61698961d; SHA256 manifiesto 2fd2a853e8b6c35fa66b2bc0fc9adba6f453f86769a041d651c3ff27efc815d5. Archivos de peso y estado se conservan privadamente; no depositar datos de mercado ni estados en repo. La réplica Ubuntu confirmada (ver cierre). 
R12.1 NOT_RUN. No acceso a etiquetas 2025–26 en R12.0. No afirmar test virgen de 2025–26 (vistos parcialmente por estudios anteriores). Requiere aprobación del uso de evaluación posterior histórica, protocolo de pruebas y multiplicidad congelado y réplica. No órdenes, gasto ni validación económica. 

## Cierre réplica Ubuntu — 19 diciembre 2026
Log recibido: siete paridades de 2024 con error máximo 0, ajuste final 11237 fases 2016–24, pesos y estados serializados verificados (bilateral 2236, residual 1260, ranking 1260). Congelación R12.0 completada en ambos entornos. El hash del manifiesto Ubuntu no se recibió y no se debe inferir igual a referencia. R12.1 permanece NOT_RUN hasta autorización explícita. No se evaluaron 2025–26.
