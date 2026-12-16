# Diccionario de métricas y definiciones matemáticas · C01

## El nivel, el extremo y el desplazamiento

Sea una ventana física completa de n ≥ 1 minutos, con filas en orden UTC `(o_i, h_i, l_i, c_i)` para i de 1 a n. Cada campo es un entero en ticks de 0,00001 USD por EUR. Un pip son 10 ticks. El tick es aquí una unidad de representación del precio, distinta de una actualización de cotización. Se exigen precios positivos y `l_i ≤ min(o_i,c_i) ≤ max(o_i,c_i) ≤ h_i`. Si la ventana es incompleta no se computa ninguna magnitud de la trayectoria completa.

| Campo | Definición | Dominio e interpretación |
|---|---|---|
| `O, Z` | `o_1, c_n` | Nivel de apertura y último cierre, en ticks. |
| `H, L` | `max h_i, min l_i` | Extremos observados en los OHLC. |
| `delta, d, s` | `Δ = Z−O`, `d = abs(Δ)`, `s = signo(Δ)` | Cambio firmado, su tamaño y signo −1, 0 o +1. |
| `A, B` | `H−O, O−L` | Excursiones hacia arriba y abajo desde O. Ambas son no negativas. |
| `R` | `H−L = A+B` | Rango. Siempre `0 ≤ d ≤ R`. |
| `GH, GL` | `H−Z = A−Δ`, `Z−L = B+Δ` | Separación final respecto a los dos extremos. Suman R. |
| `pos` | `GL/R` | Posición del cierre entre L y H, de 0 a 1. Nula si R=0. |
| `balance` | `(A−B)/R` | Asimetría respecto a O, de −1 a 1. Nula si R=0. |

**Ejemplo.** Un precio puede subir 12 ticks, volver a 3 por encima de la apertura y terminar 11 por encima. La excursión bajista desde O puede ser cero aunque exista una caída intermedia de 9 ticks. Por eso se guardan A y B además de los retrocesos.

En todo el diccionario, nulo significa `NULL` con motivo explícito. Cero es una observación válida. Para informar precios se divide entre 100.000 y para distancias en pips entre 10. Conservar siempre los enteros de origen.

## Caídas y ascensos durante el recorrido

Una trayectoria compatible P comienza en O, visita los extremos de cada barra entre su apertura y su cierre y conserva el orden de las barras. Definir `D(P) = max_{u≤v}(P_u−P_v)` y `U(P) = max_{u≤v}(P_v−P_u)`. Son distancias máximas ordenadas temporalmente [R10]. El máximo y el mínimo globales pueden no aparecer en el orden requerido.

Sea `x_0=O` y `x_i=c_i`. Aplicar las fórmulas a x da `D_c` y `U_c` exactos para cierres. Para el camino interno al minuto, definir `K_i=max(O,h_1,…,h_{i−1})` y `J_i=min(O,l_1,…,l_{i−1})`. El primer prefijo contiene sólo O. Se usan estas cuatro cotas, en ticks.

    D_inf = max sobre i de max(0, K_i−l_i, o_i−l_i, h_i−c_i)
    D_sup = max(D_inf, max sobre i de (h_i−l_i))
    U_inf = max sobre i de max(0, h_i−J_i, h_i−o_i, c_i−l_i)
    U_sup = max(U_inf, max sobre i de (h_i−l_i))

**Por qué son ajustadas.** Un máximo de una barra anterior siempre precede al mínimo actual. Dentro de cada barra la apertura precede a ambos extremos y el cierre viene al final. Esas restricciones fuerzan D_inf. Recorrer apertura, mínimo, máximo y cierre en cada barra, sin oscilaciones extra, alcanza ese límite. Invertir el orden de los extremos permite alcanzar D_sup. Reflejar los precios demuestra lo mismo para U. No se afirma que las cuatro cotas sean realizables a la vez.

Se cumple `0 ≤ D_c ≤ D_inf ≤ D(P) ≤ D_sup ≤ R` y análogamente para U. Además `max(D(P),U(P))=R`. Guardar `ancho_D=D_sup−D_inf` y `ancho_U=U_sup−U_inf`. Son incertidumbres de orden intraminuto, independientes del número de jornadas de la muestra. El punto medio de una banda carece de interpretación identificada.

## Conservación al cierre y devolución final

Al terminar cada horizonte, se conoce su propio signo s. Definir las siguientes medidas sólo cuando `s ≠ 0`. El signo de una jornada completa nunca se usa para orientar su prefijo. Estas cantidades son retrospectivas. La medición bilateral anterior sigue siendo la base para todas las filas.

| Campo | Si Δ es positivo | Si Δ es negativo |
|---|---|---|
| `F`, excursión en el sentido del cierre | A | B |
| `C_op`, excursión al otro lado de O | B | A |
| `M_c, M_inf, M_sup`, reversión interna opuesta al signo | D_c, D_inf, D_sup | U_c, U_inf, U_sup |
| `G`, desplazamiento devuelto al final | GH = H−Z | GL = Z−L |
| `conservacion` | d/A | d/B |

En ambos sentidos, `F ≥ d > 0`, `G=F−d` y `conservacion=d/F` está en (0,1]. Si Z coincide con el extremo correspondiente, se conserva 1 aun cuando existan retrocesos anteriores. La fracción devuelta es `G/F`. No se necesita almacenarla de nuevo. También `max(G,C_op) ≤ M_inf`. Una violación indica un error de orden temporal, signo o cálculo.

**Si d=0**, guardar Δ=0, d=0, s=0 y todos los campos bilaterales, incluidas las bandas D y U. Los campos de la tabla quedan nulos por `SIN_SIGNO`. No orientar por la excursión mayor. Si además R=0, los extremos coinciden y todas las cotas de caída y ascenso son cero.

**Relación con V2.** Exclusivamente en el control histórico del primer tramo de 30 minutos, reconstruir `u_inf=d/(d+M_sup)` y `u_sup=d/(d+M_inf)` para d>0. V2/P01 usan cero en u cuando d=0 y ausencia en las cotas orientadas de P01. Conservar la conversión en la prueba, sin incorporar u al contrato de salida C01. Ni la conservación ni las bandas representan probabilidades.

## Longitud, cambios de nivel y volatilidad

Definir `r_i=x_i−x_{i−1}`, `g_i=o_i−x_{i−1}` y `b_i=c_i−o_i`. Así `r_i=g_i+b_i` y `g_1=0`. El salto entre dos barras consecutivas válidas permanece medido. Un minuto ausente impide formar esa trayectoria.

| Campo | Fórmula | Unidades y límites |
|---|---|---|
| `V` | `Σ abs(r_i)` | Longitud por cierres, en ticks. |
| `Vmin` | `Σ [abs(g_i)+2(h_i−l_i)−abs(b_i)]` | Longitud mínima compatible con todos los OHLC. |
| `ef, ef_max` | `d/V, d/Vmin` | Cada una nula si su denominador es 0. Si ambas existen, `0 ≤ ef_max ≤ ef ≤ 1`. |
| `n_saltos, salto_abs` | `Σ 1[g_i≠0], Σ abs(g_i)` | Cuenta y distancia entre barras consecutivas. No atribuyen causas. |
| `Q` | `Σ r_i²` | Variación cuadrática en ticks². |
| `vol, vol_m1` | `√Q/10, √(Q/n)/10` | Escala realizada en pips y raíz del promedio cuadrático de un paso M1 en pips. |
| `RV_log` | `Σ [ln(x_i/x_{i−1})]²` | Adimensional. Calcular como suma de `[ln(x_i)−ln(x_{i−1})]²`. |

La ruta más corta por una barra visita los dos extremos en el orden más económico. Su longitud interior es dos rangos menos el cambio absoluto del cuerpo. Añadir la distancia a la próxima apertura da `d ≤ V ≤ Vmin`. Si todas las barras cierran en O pero hay mechas, V=0 y Vmin>0.

Q/n en ticks² por minuto y RV_log/n son intensidades medias. Sus raíces no son la desviación estándar centrada de P01. RV_log vincula la medición con la literatura sobre variación realizada [R11–R13]. La discretización y el ruido del BID limitan su interpretación. No se anualiza ni se presupone que la volatilidad crezca con la raíz del tiempo.

## Cuándo se alcanzan los extremos

El índice i comienza en 1 y designa la barra `[T+(i−1) min,T+i min)`. La marca de tiempo del precio extremo sólo se conoce dentro de ese intervalo. El cierre de esa barra se registra en el borde derecho del perfil, manteniendo el sello de inicio en la tabla M1.

| Campo | Definición y dominio |
|---|---|
| `iH1, iH2, nH` | Mínimo índice, máximo índice y cardinal del conjunto de barras donde `h_i=H`. Índices entre 1 y n. Cuenta barras, no visitas internas. |
| `iL1, iL2, nL` | Igual para `l_i=L`. En una trayectoria plana ambos extremos ocupan las n barras. |
| `arriba, abajo, igual` | Números de cierres por encima, debajo e iguales a O. Suman n. Publicar cada número y su razón respecto a n. |
| `cruces` | Borrar los ceros de `signo(c_i−O)` y contar cambios de signo consecutivos. Cero con menos de dos signos. |
| `vel_neta, vel_abs, ritmo` | `Δ/(10n), d/(10n), V/(10n)`, en pips por minuto. Son tasas medias, sin interpolar. |
| `n_ep_D, n_ep_U` | Número de episodios en cierres bajo un máximo o sobre un mínimo previo, respectivamente. |

Si `iH1=iL1` sólo se conoce que los primeros extremos pertenecen a la misma barra. No asignar un orden fino a partir de los índices. Si H=L basta indicar coincidencia de nivel. Para gráficos de tiempo relativo publicar como intervalo `[(i−1)/n,i/n)`.

**Episodios.** Usar `q_i=max(x_0,…,x_i)−x_i` para D y `q_i=x_i−min(x_0,…,x_i)` para U. Cada secuencia maximal de q positivo de a a b es un episodio. Guardar a, b, el primer índice de mayor profundidad, `max q_i`, duración observada b−a+1 y recuperación b+1 si b<n. Si b=n, la recuperación es nula y el episodio queda censurado. En cierres empatados con el récord q vuelve a cero. La duración cuenta observaciones M1 afectadas. No estima el tiempo intraminuto bajo un extremo.

## Ejemplos que distinguen las medidas

**Dos trayectorias artificiales.** Sumar 100.000 ticks a cada nivel de las secuencias siguientes. Cada barra abre en el nivel anterior y los extremos son los dos extremos de su cuerpo. No se supone monotonicidad intravela en el cálculo de las bandas.

| Medición | Ruta I | Ruta II |
|---|---|---|
| Apertura seguida de cuatro cierres | 0, 12, 3, 16, 11 | 0, 3, 12, 16, 11 |
| Δ, A, B, R en ticks | 11, 16, 0, 16 | 11, 16, 0, 16 |
| Devolución G y conservación | 5 y 11/16 | 5 y 11/16 |
| Descenso en cierres y banda compatible | 9 y [9,13] | 5 y [5,9] |
| Ascenso en cierres y banda compatible | 16 y [16,16] | 16 y [16,16] |
| V, Vmin y eficiencia | 39, 39 y 11/39 | 21, 21 y 11/21 |
| Q en ticks² | 419 | 131 |

Las dos rutas tienen el mismo desplazamiento final, el mismo rango y la misma devolución. La primera recorre 18 ticks más entre cierres. En ella D_c es 9 porque cae de 12 a 3. La banda alcanza 13 porque en la tercera vela el precio pudo subir de 3 a 16, volver a 3 y cerrar de nuevo en 16. La cota no afirma que haya sucedido.

**Una sola vela.** Para `(O,H,L,Z)=(100000,100040,99990,100030)`, D_c=0, D está entre 10 y 50, U entre 40 y 50, V=30 y Vmin=70. La conservación es 30/40. Al reflejar los precios alrededor de 100.000 se intercambian D y U, y se mantiene la conservación.

**Cierre en el origen.** Con niveles relativos 0, 7, 0 se obtiene d=0, R=7, V=14, D_c=U_c=7 y eficiencia 0. La conservación queda sin definir. Con cuatro barras planas en O, R, V y Q son cero y ni posición ni eficiencia tienen denominador.
