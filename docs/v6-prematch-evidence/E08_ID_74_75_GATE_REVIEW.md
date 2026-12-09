# E08 · Evidenze e lacune degli ID 74 e 75

Audit indipendente sul candidato `327c060b5ec8c581046c04a881a6b7c1ad323a2c`.
[Riscontro originale Linux](https://github.com/zarbopiero963-droid/futodds-/actions/runs/48201232470/job/147953769559).
Nessuna certificazione individuale o predittiva è attribuita da questo dossier.
Il nuovo file `test_v6_survival_e08_domain_hard.py` estende questo audit;
i suoi risultati non appartengono alla CI del candidato citato sopra.

| Prova | 74, esponenziale a tasso costante | 75, Weibull |
|---|---|---|
| Dominio | Tasso finito ≥0; tempo finito ≥0 o NaN (dato mancante). Tasso zero: nessun evento. | Forma e scala positive finite, stesso dominio del tempo. All’origine densità e hazard sono 0, 1/scala o +∞ rispettivamente per forma >1, =1 o <1. |
| FAST | `test_slot_74_exponential_hazard`: S/F ordinari, errore assoluto <1e-9. | `test_slot_75_weibull_hazard`: S/F ordinari, errore assoluto <1e-10. |
| HARD | `test_slot_74_exponential_preserves_early_event_mass`: S/F contro SciPy, rtol 2e-14 e atol 0. `test_exponential_hazard_decimal_density`: cinque campi contro Decimal, rtol 4e-13 e atol 0, inclusi tasso zero e scale estreme. | `test_slot_75_weibull_preserves_early_event_mass`: S/F contro SciPy, rtol 3e-14. `test_weibull_reference_log_ratio`: cinque campi contro Decimal, rtol 6e-13 e atol 0, inclusi singolarità all’origine e scala subnormale. |
| Proprietà | `test_slot_74_exponential_memoryless_and_time_unit_change`: assenza di memoria, CDF e cambio unità. | `test_slot_75_weibull_hazard_power_and_time_unit_change`: cumulata e hazard con legge di potenza, CDF e cambio unità. |
| Regressione e stress | Le prove di proprietà e stress sono eseguite nella regressione. Stress: 32.768 tempi tra 2⁻⁶⁰ e 450, monotonia e massa. | Stessa regressione. Stress: 32.768 tempi tra 2⁻⁶⁰ e 64, inclusi riscalamento per 2⁵⁰⁰ e CDF identica. |
| Mutazione | Il wrapper HARD individua la sostituzione di λt con λt² attraverso la proprietà esponenziale. | Il wrapper HARD individua la sostituzione dell’esponente dell’hazard da k−1 a k. |
| HARD REAL DATA | **Aperto.** Il test nella suite dati reali usa tempi [0,1,2], non esposizioni osservate. | **Aperto**, per lo stesso motivo. |

I test aggiuntivi verificano parametri non validi e il caso forma = 1 su
entrambi i motori tramite i cinque campi dell’oracolo esponenziale Decimal
a 100 cifre. Le tolleranze elencate valgono nei casi verificati, non per
l’intero dominio floating point. Proprietà, stress e mutazioni elencate
non equivalgono a una certificazione autonoma del modello.

Per chiudere il controllo real-data occorrono tempi reali di inizio ed
evento o fine del tempo regolamentare osservati e riconciliati, con esempi
sia di primo gol sia di partita senza gol (censura a destra). Il test deve
distinguere orologio assente da zero, dichiarare unità e trattamento di
recupero/supplementari, e conservare hash e provenienza. Si può verificare
la formula con parametri fissati in anticipo e lo stesso oracolo; ciò non
dimostra che quei parametri predicano gli eventi. Il gate resta aperto
finché non si esegue il collaudo con questi dati e non si verifica il
risultato sul candidato esatto.
