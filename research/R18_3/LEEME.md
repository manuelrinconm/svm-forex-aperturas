# R18.3 — ejecución WSL por etapas

Requiere el entorno previamente usado ~/.venvs/svm-aperturas-r14/bin/python, sklearn 1.8.0, numpy/pandas. No necesita descargar datos, GPU, dependencias nuevas ni modificar el repositorio local. Conservar los directorios R18.1 originales. Verificar el SHA-256 externo del ZIP comunicado en el chat, extraer en nueva carpeta y ejecutar desde ella:
```bash
(cd "$offline" && sha256sum -c SHA256SUMS.txt)
"$py" "$offline/test_r18_3.py"
"$py" -u "$offline/r18_3.py" --verify \
  --prepared "$datos/R18_1_PREP_FIX01_20261228_212258" \
  --r18-1 "$datos/R18_1_resultados_FIX01_20261228_214306"
```
Debe terminar INPUTS_VERIFIED y R18.3_PREFLIGHT_PASS, sin ajustes históricos. Las pruebas son sintéticas; un test usa 300 árboles, el integrado reduce artificialmente a 3 árboles/60 réplicas para comprobar el flujo. IGNORAR precisión/potencia sintéticas: no representan datos reales. Tras cualquier fallo, detenerse y compartir consola. Si PASS, compartir consola y esperar autorización explícita antes de iniciar --execute; el código la exige además del preflight repetido. No usar --execute por ahora. Una ejecución autorizada entrena 18 bosques de 300 árboles, CPU 2 hilos, pronósticos/bloques internos y potencia antes de 2020–24. Tiempo real y uso de memoria aún no medidos. Guardará resultados locales, hashes y matriz de pérdidas por fila; compartir sólo informe agregado. No se abren datos 2025–26 ni se hacen backtesting/dirección.
