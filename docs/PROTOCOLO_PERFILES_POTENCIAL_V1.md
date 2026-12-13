# Protocolo de perfiles de potencial observable — implementación inicial v1

Basado en la revisión independiente "Potencial observable de las sesiones de divisas" (diciembre 2026), pp. 14–17, 23–26. Esta implementación cubre medición geométrica y primera comparación descriptiva; no ejecuta todavía controles nulos, primeras llegadas ni clasificación de calidad.

## Alcance
- Usar las mismas sesiones completas auditadas 2016–2024 (se esperan 6.998); cotización BID, OHLC M1, 540 velas. Reutilizar agenda y convención de reloj provisional.
- Copiar exclusivamente el prefijo de bytes auditado, comprobando SHA-256; no interpretar datos de 2025–2026. Publicar resultados solo tras finalizar y verificar todas las sesiones. No modificar los resultados anteriores.
- Horizontes primarios: 5, 10, 15, 30, 60 y 120 minutos; control de 540 min. Todos los inicios admisibles, 541-h por sesión y horizonte. En total 3.007 intervalos por sesión incluyendo control.
- Cada inicio parte del cierre anterior, salvo el inicio de sesión (apertura inicial). Orientación retrospectiva por signo del desplazamiento final; sin reglas de trading.
- Desplazamiento d, retroceso máximo m respecto al máximo orientado previo, progreso efectivo k=d²/suma(g²), longitud de cierres y longitud mínima OHLC, cotas de retroceso por orden intravela desconocido. Precios en décimas de pip, numerador de k inferible de d, denominador exacto; m y cotas indefinidos (-1) si d=0. La masa cero se conserva en el denominador.

## Salidas
- ventanas_AAAA.npz: arrays enteros por horizonte h, ejes (sesión, inicio relativo, campo), IDs fecha/plaza. El manifiesto define el orden de campos. Representación completa y dispersable sin redondear precios; eficiencia se deriva de d/longitud cuando es positiva. El tiempo se conserva mediante el índice de inicio. Permite consultas exactas y análisis por hora, disjunto o solapado posteriores.
- perfiles_rejilla.csv: proporción de todos los inicios que cumplen simultáneamente d>=a, m<=b, k>=r, con cotas OHLC y masa cero; incluye medianas. Rejilla exploratoria común a las plazas, por horizonte, con cuartiles de ventanas de desplazamiento no nulo de 2016–2019. r=1 representa el perfil esencial sin exigir avance distribuido. Cortes no son etiquetas ni niveles óptimos; el perfil exacto se conserva en NPZ, la rejilla no reemplaza su soporte.
- comparacion_perfiles.csv: promedio de fracciones por sesión (peso igual de sesión) para 2016–2019 y 2020–2024; ambos periodos ya examinados, no son prueba ciega.
- manifiesto.json: conteos, horizontes, columnas, rejilla, versión, hash y convención temporal.

## Próximas decisiones
Tras revisar la ejecución, investigar cruces de perfiles, sensibilidad a ventanas disjuntas y localización temporal; comparar con controles nulos comunes por cronología UTC, conservar dependencia y controlar selección múltiple. El orden sobre una rejilla finita no prueba dominancia en todo el soporte. No imponer un escalar 0–100, pesos o etiqueta binaria si la evidencia no los justifica. No abrir reserva, entrenar ni simular órdenes. Primera llegada, episodios y controles nulos corresponden a módulos posteriores.

## Ejecución
Python 3 con NumPy >=1.22. Desde raíz de la rama:
```bash
python -m unittest discover -s tests -p 'test_perfiles_sesion.py' -v
python -m caracterizacion.perfiles_sesion --csv "$RUTA_BID" --auditoria outputs/caracterizacion/auditoria --salida outputs/caracterizacion/perfiles_v1
```
La salida debe ser nueva; requiere espacio local para el prefijo temporal y arrays anuales comprimidos. No se publican archivos históricos ni derivados en GitHub.

## Corrección v1.0.1
El primer procesamiento local llegó a consolidación tras las siete pruebas y los nueve años, pero abortó por una desigualdad errónea en tabla_perfiles. Si m_cierres <= m_inf <= m_fino <= m_sup, para idénticos filtros d y k resulta F(m_sup) <= F(m_fino) <= F(m_inf) <= F(m_cierres). Las cotas son del perfil con retroceso intravela, no del perfil de cierres. Se corrige el invariante y se añade una prueba de regresión que incluye una vela con 0 pips de retroceso entre cierres, cota inferior de 1 pip y superior de 5 pips. No se modifica la medición ni los criterios. La ejecución abortada elimina el directorio temporal; repetir con el mismo destino si no existe. La nueva prueba y la ejecución íntegra quedan pendientes de verificación local.
