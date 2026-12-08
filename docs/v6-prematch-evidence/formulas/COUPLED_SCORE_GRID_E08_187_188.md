# E08 · Griglia dei punteggi e copula gaussiana

**187.** Con tasso Poisson λ, la probabilità marginale sul supporto
finito 0…K è p(k) = (λ^k/k!) / Σ(i=0…K)(λ^i/i!). Ogni marginale
viene troncata e rinormalizzata separatamente, prima di applicare la
copula. Non equivale a condizionare congiuntamente una legge dipendente
illimitata. Per λ=0 tutta la massa è su zero. Le ricorrenze relative
ancorate a min(floor(λ),K) evitano di moltiplicare tutte le masse
per exp(−λ) prima della normalizzazione.

Le celle sono differenze rettangolari di C(Fhome,Faway). In indipendenza
si usa direttamente il prodotto esterno, evitando differenze che
annullerebbero alcune celle minuscole. Per i casi dipendenti, masse
negative oltre 64 epsilon float64 provocano un errore, come margini
o normalizzazione fuori tolleranza. Le celle molto piccole possono
restare al di sotto della risoluzione delle differenze.

**188.** Cρ(u,v) è la distribuzione normale bivariata standard
valutata in x=Φ⁻¹(u), y=Φ⁻¹(v), con |ρ|<1. L'identità condizionale
integra φ(x)Φ((y−ρx)/sqrt((1−ρ)(1+ρ))) fino al quantile della marginale
minore. Il calcolo scala la densità per quella marginale; il tratto
di sinistra omesso ha probabilità scalata non superiore a exp(−40).
L'errore stimato della quadratura deve essere ≤2e−13 sulla scala
normalizzata, oppure ≤4e−14 se accompagnato da un messaggio numerico
del quadratore. Questi sono criteri di accettazione numerici, non
garanzie di errore matematico globale. Si preservano bordi,
indipendenza, simmetria e limiti di Fréchet.

Oracoli: polinomi Decimal su supporto finito, differenze Clayton a
100 cifre; per la Gaussiana un'identità analitica al quadrante
mediano, integrazione diretta senza il cutoff implementativo, e
quattro griglie dipendenti verificate come integrali delle singole
celle, senza differenze di valori della CDF di produzione.
Contesto matematico: [Plackett (1954)](https://doi.org/10.1093/biomet/41.3-4.351)
e [Clayton (1978)](https://doi.org/10.1093/biomet/65.1.141).
Non risulta qualificato il fit a dati reali, il cutoff provider, il
LIVE o la validazione predittiva.
