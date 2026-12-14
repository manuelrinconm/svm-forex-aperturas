# P05.1–P05.2 — Preparación reproducible del ensayo retrospectivo

Autorización ratificada en P05_0_RATIFICACION_RETROSPECTIVA.md. No certifica reloj ni recepción. Fuente congelada P01 c36d82f003c9cdbfef264e93e00f83880e13c795; no histórico bruto ni reserva.

## Implementación
caracterizacion/preparar_ensayo_p05.py verifica SHA-256 de los tres CSV P01, agenda esperada de 7044 claves y unión exacta por fecha/plaza/apertura UTC. Genera entradas.csv (cuatro columnas permitidas A30, R, E30, X30 y metadatos de agenda/cobertura previa) y objetivos.csv (d, u_inf, u_sup y observabilidad posterior), físicamente separados. La emisión depende sólo de cobertura/validez previa de 60 minutos; no de post30 ni de elegibilidad retrospectiva. Mantiene ceros V2. Manifiesto incluye huellas y fronteras anuales 2018–2024; elimina fechas UTC de ajuste cuyo intervalo alcance la primera entrada de evaluación. No hay ajuste. Cinco pruebas sintéticas cubren independencia del futuro en derivados, ventana corta, ausencia previa, ceros y rechazo de reserva/reloj incorrecto. No sustituyen pruebas de invariancia sobre OHLC original ni acreditan recepción.

## Resultados esperados (ya comprobados independientemente sobre derivados)
7044 agenda; 7019 emisiones teóricas; 7013 puntuables, cinco externos con 781/780/780/777/781 eventos respectivamente; 3899 en total. Cero purgas en fronteras anuales bajo convención provisional. Los recuentos se compararán al ejecutar Python.

## Reproducción
```bash
uv run --no-project --python 3.12 --with-requirements requirements-ml.txt python -m caracterizacion.preparar_ensayo_p05 --source research/predictiva/p01 --salida outputs/predictiva/p05_ensayo
```

Estado: módulo y pruebas publicados; CI y ejecución integral pendientes de verificación. P05.3 requiere cerrar especificación de ajuste, potencia, fallos y familia de contrastes según PROTOCOLO_PREDICTIVO.md, sin seleccionar a partir de errores externos. P05.4 realizará primero controles y validación interna para potencia. No se entrenaron modelos, no se simuló negociación, reserva 2025–2026 cerrada.
