# E08 · Sopravvivenza e rischi concorrenti (74–77)

**74, esponenziale.** Con tasso $\lambda$ e tempo non negativo,
$H(t)=\lambda t$, $S(t)=\exp[-H(t)]$, $F(t)=-\mathrm{expm1}[-H(t)]$.
La densità è valutata come $\exp[\log\lambda-H(t)]$ per non perdere una
densità rappresentabile quando $S$ è troppo piccola. A tasso zero, nessun
evento. [Espressioni NIST](https://www.itl.nist.gov/div898/handbook/eda/section3/eda3667.htm).

**75, Weibull.** Scala $\lambda$ nelle unità del tempo, forma $k$ positiva
adimensionale. $H(t)=(t/\lambda)^k$, $h(t)=(k/\lambda)(t/\lambda)^{k-1}$,
$f=h\exp(-H)$. Il rapporto è valutato nello spazio log quando il
rapporto floating point va fuori scala. I limiti a t=0 sono 0, $1/\lambda$
o infinito per $k>1$, $k=1$ o $k<1$. [Espressioni NIST](https://www.itl.nist.gov/div898/handbook/eda/section3/eda3668.htm).

**76, integrali.** Media della Weibull $\lambda\Gamma(1+1/k)$ e
mediana $\lambda(\log2)^{1/k}$, con scala inclusa prima
dell'esponenziazione. Per l'esponenziale, media $1/\lambda$ e mediana
$\log 2/\lambda$. Se il tasso è zero, media e mediana sono infinite.
Il test di una mediana subnormale verifica il tempo arrotondato e la
sopravvivenza a quel tempo, non un'uguaglianza impossibile a 0,5.

**77, competizione costante.** Per tassi diversi $\lambda_i$, a
$u=\sum_i\lambda_i>0$, la massa della causa $i$ è
$\int_0^t\lambda_i\exp(-us)\,ds$; la somma coincide con $F(t)$.
Le quote di causa sono calcolate prima che il totale non scalato possa
traboccare. Con tutti i tassi zero e tempi presenti la massa è zero.
Non è una stima non parametrica né una prova di correttezza con hazard
variabili per minuto. Il riferimento valuta l'integrale chiuso in Decimal.

**Perimetro comune:** tempo finito non negativo o NaN assente; età
infinite o negative rifiutate. I risultati matematici possono saturare
quando il valore esatto è fuori scala. Indipendenza numerica, casi
limite e coscienza della precisione sui casi nominati; non promessa
per l'intero dominio float. Nessun dato di tempo/censura qualificato
usato in questo lotto; nessun training o metrica predittiva.
