# R15.2 — Resultado exploratorio
Prerregistro c7db803ae41a57ce4495f2506b26afcf44743fa0; código c38b3d1f6ea963a466428dd543df179c0e8d4ec4. Ejecución de referencia local con caché certificada, sólo 2016–24. Réplica Ubuntu completada el 20-12-2026. 11637 fases completas. Pruebas de prefijo, reflexión, constancia y paridad con candidatos R14.4 PASS. Conteos 22339/18028/14406/9668 (min restante 20, horizontes 5/15/30/60). CONTROL reproduce los resultados de R15.1 a seis decimales.

## Brier, 2021–24

| Min | Pendiente | HIST_TRAY | CONTROL | REG | MULTI |
|---:|---:|---:|---:|---:|---:|
|5|20|0.055015|0.055155|0.055171|0.055316|
|5|30|0.038464|0.038494|0.038523|0.038630|
|15|20|0.053819|0.053963|0.053997|0.054136|
|15|30|0.035292|0.035277|0.035289|0.035334|
|30|20|0.051836|0.051999|0.052066|0.052283|
|30|30|0.031213|0.031315|0.031322|0.031392|
|60|20|0.043038|0.043034|0.043312|0.043767|
|60|30|0.023237|0.023409|0.023535|0.023767|

## Precisión, selección causal 2022–24

| Min | Pendiente | HIST_TRAY | CONTROL | REG | MULTI |
|---:|---:|---:|---:|---:|---:|
|5|20|0.230682|0.251678|0.244596|0.238040|
|5|30|0.139429|0.150113|0.143021|0.135574|
|15|20|0.243697|0.244076|0.235223|0.226716|
|15|30|0.148594|0.141570|0.138243|0.137306|
|30|20|0.216282|0.227673|0.225405|0.211111|
|30|30|0.119829|0.116959|0.110315|0.116006|
|60|20|0.192488|0.194958|0.188908|0.187156|
|60|30|0.101266|0.094382|0.096019|0.091133|

0/8 gates primarios Brier; 0/8 gates selección. MULTI empeora Brier vs ambas referencias en 8/8; REG también empeora vs CONTROL en 8/8. MULTI no supera la precisión de CONTROL en ninguna combinación. No adoptar. No implica imposibilidad de predecir dirección ni que todos los contextos multisesión carezcan de señal. No modificar R14.5. Siguiente hipótesis propuesta: requerir señal incremental condicionada a un estado observable de ruptura/reanudación; comparar puntos de decisión de evento vs ventanas fijas con etiquetas de alcance limpio desde apertura y control de tiempo restante. Debe prerregistrarse y no reutilizar 2025–26 como confirmación independiente.

Réplica Ubuntu: SHA normalizado PASS 2016–24; 11637 fases completas, prefijo/reflexión y paridad exacta de candidatos PASS. Brier, selección y gates reproducidos a precisión impresa, 0/8 y 0/8. Cierre negativo confirmado; no adoptar.
