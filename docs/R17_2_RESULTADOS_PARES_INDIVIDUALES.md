# R17.2 — Dictamen retrospectivo NO ADOPTAR (recibo de terminal)

Fecha: 21-12-2026 Colombia. Fuente: terminal WSL aportada directamente por Manuel. Código ejecutado desde commit 27a82f904691fb42aa1c29984cad7fe969f8ca2b; comando del propietario (no se imprimió verificación SHA externa de R17.2 en este recibo). Protocolo previo: [R17.2](R17_2_PROTOCOLO_PARES_INDIVIDUALES.md). Estado reportado EXPLORATORY_COMPLETE, 4/4 self-tests PASS; paridad exacta de 11.237 fases 2016–24; cotejo de R17.1 PASS antes de ajustar candidatos; error máximo de paridad previo 0.0 en los cuatro horizontes. OOF 2020–24: 6424, 6427, 6428, 5891 evaluaciones comunes dependientes, suma 25.170. 0/48 contrastes; 0/24 gates par/h; ningún candidato adoptado. No sumar evaluaciones como fases independientes. 

## Resultados puntuales
Reducción relativa porcentual del Brier conjunto de cuatro estados futuros desde C (positivo = menor error). Valores redondeados a seis decimales; los IC simultáneos, resultados por año, cobertura y diagnósticos individuales quedan pendientes de cotejar contra el JSON agregado.

| Par | 5 vs GEOM | 15 vs GEOM | 30 vs GEOM | 60 vs GEOM | 5 vs OWN | 15 vs OWN | 30 vs OWN | 60 vs OWN |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| GBPUSD | -0.027838 | -0.007198 | -0.059515 | -0.016354 | -0.005163 | -0.000457 | +0.012570 | -0.014675 |
| AUDUSD | -0.071615 | -0.028061 | -0.074396 | -0.030001 | -0.048931 | -0.021318 | -0.002300 | -0.028322 |
| NZDUSD | -0.062259 | -0.019383 | -0.081546 | -0.021851 | -0.039577 | -0.012641 | -0.009445 | -0.020173 |
| USDCAD | -0.026575 | -0.010494 | -0.074927 | -0.009040 | -0.003901 | -0.003753 | -0.002830 | -0.007361 |
| USDCHF | -0.026532 | -0.005333 | -0.077168 | -0.031476 | -0.003858 | +0.001409 | -0.005070 | -0.029797 |
| USDJPY | -0.024489 | +0.003812 | -0.075912 | -0.018489 | -0.001816 | +0.010553 | -0.003815 | -0.016810 |

23/24 empeoran GEOM_R50; 21/24 empeoran OWN. Mejor vs GEOM_R50 USDJPY 15 min (+0.0038115903%); mejor vs OWN GBPUSD 30 min (+0.0125700456%). Ambas muy inferiores al gate de estimación >=1%; ninguno de los 48 contrastes satisface siquiera ese componente. Por tanto NO ADOPTAR es inequívoco según el recibo aun sin IC; no afirmar que todos los IC cruzan cero o que sus LS <1% hasta leer el informe. La evidencia no demuestra ausencia universal de información interpares ni es confirmación independiente. 

## Decisión y siguiente paso
Cerrar familia de retornos 30min signados para orientación, promedio R17.1 e individuales R17.2; no seleccionar o combinar automáticamente los mejores, buscar otras ventanas o modificar el gate tras resultados. Cierre según protocolo. Mantener GEOM_R50 congelado; B1/B confirmatorio pendiente, A3.1 aplazada, A4P provisional y reserva 2025–26 intacta. No despliegue, trading, actualización de software S00–S06 ni afirmaciones de rentabilidad. 

Solicitar al propietario el JSON local `/mnt/c/Estrategia SVM Quant/Datos/R17_2_resultados_20261221_224623/informe_R17_2.json` (solo agregados) para revisar IC, consistencia anual y cobertura. Ruta Windows `C:\Estrategia SVM Quant\Datos\R17_2_resultados_20261221_224623\informe_R17_2.json`. No se requiere repetir ejecución ni enviar CSV.

Propuesta para discutir con Manuel (no preregistrada ni autorizada aún): nueva hipótesis R17.3 de información exógena sobre magnitud/intensidad, no orientación: actividad/volatilidad realizada y dispersión agregada de otros pares calculadas exclusivamente con M1 BID cerradas y retardo conservador. Evaluar primero no redundancia con R16.15-B/C y R17.1/2; usar control de volatilidad EURUSD propio además de GEOM_R50 y cohorte común, distribución de amplitud/excursiones futuras con scoring propio como CRPS y Brier, diseño causal y umbrales/IC preespecificados. Mantener simetría direccional y ancla O, h=5/15/30/60, no confundir amplitud con pronóstico de dirección o desempeño financiero. Candidato requiere protocolo antes de acceso a resultados, revisión de potencia y autorización de Manuel. No iniciar más optimizaciones de orientación por inercia.
