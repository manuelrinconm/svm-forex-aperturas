# Referencias y fundamento de las decisiones · C01

## Mercado de divisas y horarios

**R1 · Banco de Pagos Internacionales (2022).** [OTC foreign exchange turnover in April 2022](https://www.bis.org/publications/202210-commentary-otc-derivatives). La encuesta trienal documenta la distribución geográfica de la negociación extrabursátil. Justifica observar varios centros. No proporciona una campana de cierre única ni identifica al agente detrás de una barra BID.

**R2 · Cai, F., Howorka, E. y Wongswan, J. (2006).** [Transmission of Volatility and Trading Activity in the Global Interdealer Foreign Exchange Market](https://www.federalreserve.gov/econres/ifdp/transmission-of-volatility-and-trading-activity-in-the-global-interdealer-foreign-exchange-market-evidence-from-electronic-.htm), Federal Reserve, IFDP 863. Distinguen cinco regiones temporales con datos EBS de volumen regional, entre ellas dos traslapes. Fundamenta la partición. Las fronteras fijas de C01 no replican su identificación empírica con volumen.

**R3 · Ito, T. y Hashimoto, Y. (2006).** Intra-Day Seasonality in Activities of the Foreign Exchange Markets. NBER 12413. [DOI](https://doi.org/10.3386/w12413). Sus resultados para participantes de Tokio, Londres y Nueva York motivan conservar perfiles de hora y plaza separados. No justifican imponer una forma intradiaria común.

**R4 · FOREX.com.** [Forex Market Hours and Trading Times](https://www.forex.com/en-uk/trading-guides/forex-market-hours/), tabla de horas locales. Apoya las anclas elegidas, Tokio hasta las 18:00 y Nueva York hasta las 17:00. Documenta la alternativa de Londres hasta las 16:00.

**R5 · IG.** [UK Forex Market Hours](https://www.ig.com/uk/learn/trading/when-is-the-forex-market-open-and-when-should-you-trading-in-the-191106), sección de horario local británico. Documenta el cierre de Londres a las 17:00. Se toma únicamente esa convención local. Los equivalentes UTC de las tres plazas se calculan de forma independiente.

R4 y R5 son guías comerciales consultadas el 15 de diciembre de 2026. Tienen un papel distinto de los estudios de microestructura. No acreditan el horario del proveedor, sus festivos ni un cierre óptimo.

## Relojes y geometría de precios

**R6 · IANA.** [Time Zone Database](https://www.iana.org/time-zones). Historial de reglas por zona. La referencia concreta para C01 está en [control.json](ANEXOS/control.json), con versión y huella de cada archivo. La documentación de [zoneinfo en Python](https://docs.python.org/3/library/zoneinfo.html) explica la búsqueda de datos y la carga con `ZoneInfo.from_file`. Se evita depender de que el sistema operativo y el paquete instalado tengan la misma versión.

**R7 · Gobierno del Reino Unido.** [When do the clocks change?](https://www.gov.uk/when-do-the-clocks-change). Último domingo de marzo y de octubre en el régimen del piloto. Fundamenta las pruebas a ambos lados de las transiciones de Londres.

**R8 · NIST.** [Daylight Saving Time Rules](https://www.nist.gov/pml/time-and-frequency-division/popular-links/daylight-saving-time-dst). En el régimen estadounidense aplicable desde 2007, segundo domingo de marzo y primer domingo de noviembre. Explica los intervalos de desfase con Londres.

**R9 · NICT, Japón.** [Japan Standard Time](https://www.nict.go.jp/en/sts/jst.html). Documenta el desfase japonés de nueve horas. La aplicación a fechas específicas se realiza con Asia/Tokyo.

**R10 · Goldberg, L. R. y Mahmoud, O. (2014).** Drawdown: From Practice to Theory and Back Again. [DOI](https://doi.org/10.48550/arXiv.1404.7493). Fundamenta la importancia del orden de máximos y mínimos. Aquí se trabaja con variaciones aditivas del precio BID en ticks, sin carteras ni retornos de estrategias.

**Procedencia de las fórmulas.** Las cotas orientadas y la longitud mínima constan en [perfiles_sesion.py](https://github.com/manuelrinconm/svm-forex-aperturas/blob/0433d16bd21963c488fe6c2668f727d4919bc8d1/caracterizacion/perfiles_sesion.py). La extensión bilateral, su demostración para ambos signos y su verificación por enumeración se detallan en el [diccionario](DICCIONARIO_METRICAS.md) y el [plan de pruebas](PLAN_PRUEBAS.md). No se atribuye a R10 una fórmula de reconstrucción OHLC.

## Variación realizada y estadística descriptiva

**R11 · Andersen, T. G., Bollerslev, T., Diebold, F. X. y Labys, P. (2001).** Modeling and Forecasting Realized Volatility. NBER 8160. [DOI](https://doi.org/10.3386/w8160). Proporciona el fundamento de la variación realizada con rendimientos intradía. La suma cuadrática en ticks es una medida de escala del proyecto. El análogo en logaritmos expresa una magnitud relativa.

**R12 · Aït-Sahalia, Y. y Mykland, P. A. (2003).** How Often to Sample a Continuous-Time Process in the Presence of Market Microstructure Noise. NBER 9611. [DOI](https://doi.org/10.3386/w9611). La frecuencia de observación y el ruido de microestructura influyen en la medición. M1 aquí pertenece a la fuente. No se ha determinado una frecuencia óptima.

**R13 · Andersen, T. G. y Bollerslev, T. (1996).** DM-Dollar Volatility: Intraday Activity Patterns, Macroeconomic Announcements, and Longer Run Dependencies. NBER 5783. [DOI](https://doi.org/10.3386/w5783). Motiva desglosar por tiempo y atender a dependencia. Su muestra histórica de otro par no permite extrapolar cifras al EUR/USD del piloto.

**R14 · Hyndman, R. J. y Fan, Y. (1996).** Sample Quantiles in Statistical Packages. The American Statistician, 50(4), 361–365. [DOI](https://doi.org/10.1080/00031305.1996.10473566) · [Página del autor](https://robjhyndman.com/publications/quantiles/). Documenta diferencias entre definiciones. El tipo 7 mantiene la interpolación del código descriptivo previo. Se fija la fórmula explícita.

**R15 · Künsch, H. R. (1989).** The Jackknife and the Bootstrap for General Stationary Observations. Annals of Statistics, 17(3), 1217–1241. [DOI](https://doi.org/10.1214/aos/1176347265). Sustenta el remuestreo de tramos contiguos bajo dependencia. Las longitudes, la estratificación anual y el número de réplicas son decisiones propuestas para este estudio.

Fuentes consultadas el 15 de diciembre de 2026. Las referencias sustentan métodos y convenciones. Las cifras del calendario y la geometría sintética se pueden reproducir sin conectarse a un proveedor.
