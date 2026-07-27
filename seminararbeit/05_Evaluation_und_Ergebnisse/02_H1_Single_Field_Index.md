# 5.2 H1: Single-Field-Index

Im Kategoriefilter untersucht die Baseline bei jeder Skala die vollständige Collection. Der Single-Field-Index beschränkt die geprüften Dokumente dagegen auf die Treffer der Kategorie `Sports`: 1.861 von 10.000, 18.193 von 100.000 und 90.288 von 500.000 Dokumenten. Bei der größten Skala sinkt der Suchaufwand damit von 500.000 auf 90.288 Dokumente beziehungsweise um rund 81,9 %. Der Plan wechselt von `COLLSCAN` zu `IXSCAN`; das Verhältnis von untersuchten zu zurückgegebenen Dokumenten beträgt mit Index 1,0.

Der beobachtete Laufzeitmedian geht bei 500.000 Dokumenten von 80 auf 50 ms und damit um 37,5 % zurück. Die Laufzeit sinkt somit nicht proportional zur strukturellen Arbeit, zeigt aber in dieselbe Richtung.

Die mittleren 50 % der indexgestützten Messwerte liegen zwischen 50 und 51 ms; bei der Baseline betragen beide Quartile 80 ms. Die beobachtete Differenz tritt damit in allen fünf Wiederholungen konsistent auf.

**H1 wird durch den Referenzlauf unterstützt.**

![Untersuchte Dokumente pro zurückgegebenem Dokument beim Kategoriefilter](../../artifacts/runs/2026-07-24_125640_942965_seminar_0ef8d0a0/charts/single_field_effizienz.svg)

*Abbildung: Effizienz des Single-Field-Indexes. Eigene Darstellung auf Grundlage des Referenzlaufs `2026-07-24_125640_942965_seminar_0ef8d0a0`.*
