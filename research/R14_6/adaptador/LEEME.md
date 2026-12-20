# R14.6-B — Uso técnico local
Requiere Python 3.12.16 y versiones en requirements.txt. Sólo cargar modelos/estados joblib propios y verificados, nunca de terceros. No ejecutar python -O.
 
El paquete contiene código, motor congelado y prueba técnica, no fuentes M1, estado privado ni pesos. Estos últimos están en R14_6_A_estado_actualizado_2026_12_07.zip. Para reconstruir los tests desde cero, conservar el árbol de trabajo R09_1_tensores, R12_2/tmp y R14_5/resultados tal como en la investigación, poner este directorio en R14_6/adaptador y ejecutar desde la raíz:
 
    PYTHONPATH=R14_5:R14_6/adaptador python -u R14_6/adaptador/probar.py
 
Para consultar la CLI desde el paquete (motor en el mismo directorio):
 
    python cli.py --help
 
La CLI necesita prefijos M1 normalizados acumulativos t.npy y b.npy, segmento C03 original y SHA previamente registrado, hora UTC con offset, y pesos/estado verificados. No se debe iniciar con una brecha temporal ni alimentar una fase posterior saltando la secuencia. No usar en vivo. Próxima fase R14.6-C certificará la fuente nueva y el sello externo.
