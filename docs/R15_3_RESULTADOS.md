# R15.3 — Resultados de referencia
20-12-2026. Prerregistro 5834b461b180a52d55f19268028a0fd6ccbdbcbc; código final 611502acee838c07027bb68a1319a18b4d7af914. La primera ejecución falló al guardar por sombra de variable; corregido sin modificar hipótesis, variables, ajuste ni contrastes. Ejecución completa con caché certificada 2016–24. Réplica Ubuntu pendiente. Paridad de candidatos y etiquetas R14.4, pruebas de reflexión/prefijo y adversidad PASS. Entrenamiento por años, 3850 fases comunes en selección 2022–24.

| Mínimo | Política | Seleccionadas | Aciertos | Cobertura % | Precisión % | Aciertos/100 fases | Min mediana |
|---:|---|---:|---:|---:|---:|---:|---:|
|20|FIJO5|893|213|23.19|23.85|5.53|5|
|20|FIJO15|803|192|20.86|23.91|4.99|15|
|20|FIJO30|747|164|19.40|21.95|4.26|30|
|20|FIJO60|560|106|14.55|18.93|2.75|60|
|20|HIST5|880|203|22.86|23.07|5.27|5|
|20|HIST15|833|203|21.64|24.37|5.27|15|
|20|HIST30|823|178|21.38|21.63|4.62|30|
|20|HIST60|639|123|16.60|19.25|3.19|60|
|20|RUPTURA|855|208|22.21|24.33|5.40|8|
|20|EXPANSION|460|105|11.95|22.83|2.73|18|
|20|REANUDACION|218|44|5.66|20.18|1.14|31|
|30|FIJO5|876|125|22.75|14.27|3.25|5|
|30|FIJO15|770|101|20.00|13.12|2.62|15|
|30|FIJO30|657|71|17.06|10.81|1.84|30|
|30|FIJO60|411|37|10.68|9.00|0.96|60|
|30|HIST5|875|122|22.73|13.94|3.17|5|
|30|HIST15|747|111|19.40|14.86|2.88|15|
|30|HIST30|701|84|18.21|11.98|2.18|30|
|30|HIST60|474|48|12.31|10.13|1.25|60|
|30|RUPTURA|828|118|21.51|14.25|3.06|8|
|30|EXPANSION|404|50|10.49|12.38|1.30|17|
|30|REANUDACION|112|7|2.91|6.25|0.18|32|

0/6 gates contra las 8 referencias. Ruptura es la alternativa más cercana a fijos: 20 pendientes 24.33% vs HIST15 24.37% y FIJO5 23.85%; aciertos por 100 fases 5.40 vs FIJO5 5.53. 30 pendientes 14.25% vs HIST15 14.86%. No hay mejora confirmada. Expansión y reanudación reducen las oportunidades mucho más que ruptura, sin compensación de precisión. Ruptura ocurre en 99.48% de fases (mediana minuto 8), expansión 66.65% (19), reanudación 37.51% (35). No adoptar. No se demuestra imposibilidad general de modelos por eventos. Brier descriptivo no es contraste causal entre diferentes tiempos de riesgo. Modelo compartido logístico, no se reevaluó HIST_TRAY a la hora exacta de cada evento. 2025–26 no evaluados; sin retorno económico. Próximo paso propuesto: estudiar si la distribución bilateral puede actualizarse de manera acumulativa con nueva información, sin elegir únicamente un instante o evento; evaluar pronósticos en los mismos tiempos, sin confundir el efecto del horizonte con una mejora.
