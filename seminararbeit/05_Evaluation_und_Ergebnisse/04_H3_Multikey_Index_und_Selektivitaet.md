# 5.4 H3: Multikey-Index und Selektivität

Das Multikey-Experiment vergleicht zwei unterschiedlich häufige Werte desselben `tags`-Arrays. `outdoor` trifft bei 500.000 Dokumenten 269.504 Produkte beziehungsweise 53,9 % der Collection. Der Multikey-Index reduziert die untersuchten Dokumente von 500.000 auf diese Treffermenge, der Laufzeitmedian steigt jedoch gegenüber der Baseline von 109 auf 144 ms. Der verwendete Index verringert damit den strukturellen Suchaufwand, bringt für diese breite Ergebnismenge aber keinen Laufzeitvorteil.

`limited` trifft dagegen 99.602 Dokumente beziehungsweise 19,9 % der Collection. Auch hier entspricht die Zahl untersuchter Schlüssel und Dokumente mit Index genau der Treffermenge. Der Laufzeitmedian sinkt von 114 ms bei der Baseline auf 59 ms mit Multikey-Index. Die gegensätzlichen Zeitwerte sind mit zusätzlicher Index- und Dokumentzugriffsarbeit bei einer großen Treffermenge vereinbar; die einzelnen internen Kostenanteile wurden jedoch nicht separat gemessen. Beide Varianten zeigen damit, dass eine tatsächliche Indexnutzung nicht automatisch einen Laufzeitgewinn bedeutet.

Die Quartilsbereiche bestätigen das Muster innerhalb des Laufs: Für `outdoor` liegen sie bei 108 bis 110 ms ohne und 143 bis 146 ms mit Index. Für `limited` stehen 114 bis 114 ms der Baseline den 58 bis 60 ms des Multikey-Indexes gegenüber.

**H3 wird durch den Referenzlauf unterstützt.**

![Multikey-Index bei unterschiedlicher Selektivität](../../artifacts/runs/2026-07-24_125640_942965_seminar_0ef8d0a0/charts/multikey_selektivitaet.svg)

*Abbildung: Einfluss der Tag-Häufigkeit auf den beobachteten Multikey-Nutzen. Eigene Darstellung auf Grundlage des Referenzlaufs `2026-07-24_125640_942965_seminar_0ef8d0a0`.*
