# Calificación descriptiva V2 — 13 diciembre 2026

## Dictamen y alcance
Se acepta la sustitución parcial de V1 propuesta en la auditoría independiente "Calificación de sesiones del EUR/USD: auditoría independiente de V1 y propuesta V2" (pp. 19–29). V1 se conserva intacta. V2 describe magnitud típica y forma relativa por horizonte; no es una nota global, una etiqueta predictiva aprobada ni una estrategia.

Para cada sesión completa y h=5,10,15,30,60,120,540 minutos, N=541-h. d es el desplazamiento absoluto entre extremos temporales de la ventana, m el retroceso orientado de cierres, mi/ms las cotas intravela de retroceso (inferior/superior). Se calcula u(d,b)=d/(d+b) si d>0, y cero si d=0. D=mediana(d)/10 en pips; U_inf=mediana(u(d,ms)), U_sup=mediana(u(d,mi)), U_cierres=mediana(u(d,m)). Siempre U_inf<=U_sup<=U_cierres. El control h=540 representa un único comienzo, no cobertura de inicios. La mediana de forma usa fracciones racionales exactas para empates. El algoritmo ordena en float64 con denominadores <=2^26, que garantizan separación de racionales distintos, y recupera exactamente las fracciones centrales. No se elige una ventana óptima.

Se publican D y sus cuartiles y máximo, forma y sus cuartiles, masa d=0, soporte conjunto d>=D y u inferior>=U_inf (d>0), medianas de retroceso absoluto, k, eficiencia de cierres y su cota, inicios por signo, vista del inicio cero y campos de trazabilidad. Los NPZ de perfiles v1.0.1 conservan el perfil conjunto y el índice de inicio para consultas. La interfaz percentil usa rango medio frente a referencia 2016–2019 por plaza/h: p_D contra D de referencia; p_fino_inf contra U_sup de referencia y p_fino_sup contra U_inf de referencia. Las bandas son de identificación, no de confianza ni probabilidades de éxito. La comparación suficiente de dos sesiones exige D_a>=D_b y U_inf_a>=U_sup_b, una estricta; se implementa como función sobre valores exactos, sin imponer ranking total ni generar recuentos de dominancia como etiquetas.

## Ejecución y verificación
Módulo caracterizacion/calificar_sesiones_v2.py. Python >=3.11 y NumPy. Se procesaron los nueve NPZ y sesiones_caracterizadas.csv adjuntados al chat, con NumPy 2.3.5. Se registran SHA-256 de entradas y salida y se publica atómicamente. Se verificaron claves contra la caracterización, anclas de calendario, conteos de ventanas, D frente a cada mediana previa, geometría y cotas. 6.998 sesiones, 41.988 perfiles primarios, 6.998 controles, 48.986 filas únicas, 46 columnas y ningún percentil ausente o banda invertida. Las seis pruebas nuevas pasaron en el entorno de análisis (mismo cuerpo de pruebas, importación local). SHA-256 del CSV generado: 5b27ad6e62509d66cfafdb447f2991f252fbad09787081c80876414e5419eb76. Los archivos derivados no se suben a GitHub. No se leyó el histórico original ni la reserva 2025–2026.

```bash
outputs/.venv-perfiles/bin/python -m unittest discover -s tests -p 'test_calificar_sesiones_v2.py' -v
outputs/.venv-perfiles/bin/python -m caracterizacion.calificar_sesiones_v2 --perfiles outputs/caracterizacion/perfiles_v1 --caracterizadas outputs/caracterizacion/sesiones/sesiones_caracterizadas.csv --salida outputs/caracterizacion/calificacion_v2
```
La salida debe ser nueva. El manifiesto identifica las entradas; no certifica por sí mismo su autenticidad ni el proveedor. El reloj sigue provisional.

## Resultados y reproducción del informe independiente
Londres 2024-07-29, h=30: D=4,5 pips, U_inf=0,584615..., U_sup=0,585365..., p_D=38,04243, p_fino=[100,100], inicio cero=7,1 pips, retroceso superior mediano=3,3 pips.
Nueva York 2022-06-16, h=30: D=13,9 pips, U_inf=0,54185..., U_sup=0,544304..., p_fino=[99,4214,99,8071], retroceso superior mediano=13,1 pips. Casos coincidentes con el informe, no seleccionados como operaciones.

Mediana de las tres medianas por plaza del ancho percentil de forma, 2020–2024: 83,85 puntos (5m), 25,65 (10m), 10,03 (15m), 2,17 (30m), 0,58 (60m), 0,19 (120m). La resolución intravela impide muchas comparaciones cortas. No es prueba de que 30m sea el horizonte óptimo.

## Pendientes
La implementación nuclear es operativa y verificada sobre derivados, no es aprobación predictiva. Mantener separados inicio cero, toda la sesión e impulsos. Los anexos horarios y fases disjuntas, evaluación exhaustiva de comparabilidad, sensibilidad, confirmación documental del reloj y referencia cronológica móvil son pasos de validación posteriores. No se modificaron los módulos V1 ni el control N1; se mantienen sus limitaciones y las observaciones de ingeniería del informe. Controles adicionales N1/N2 únicamente si se pretende afirmar estructura no aleatoria, no como requisito para medir D y U. Sin entrenamiento, backtesting, nota única ni apertura de reserva. Siguiente paso: fijar con el usuario el objeto que se desea anticipar (apertura o sesión completa), validar la medición y diseñar el protocolo predictivo antes de entrenar.
