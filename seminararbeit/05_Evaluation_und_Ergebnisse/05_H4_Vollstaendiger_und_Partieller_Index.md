# 5.5 H4: Vollständiger und partieller Index

Der aktive Produkt-Lookup liefert genau ein Dokument. Ohne benutzerdefinierten Index untersucht MongoDB bei der größten Skala 500.000 Dokumente und benötigt im Median 101 ms. Sowohl der vollständige `productId`-Index als auch der Partial Index für aktive Produkte untersuchen jeweils einen Indexschlüssel und ein Dokument. Ihre berichteten Laufzeitmediane liegen unter der Millisekundenauflösung von `executionTimeMillis`. <!-- UNCHECKED: MongoDB Inc., Explain Results, 2026 -->

Daraus wird weder eine Laufzeit von exakt null noch ein unbegrenzter Beschleunigungsfaktor abgeleitet.

Der vollständige Index belegt 21,56 MiB, der Partial Index 17,27 MiB. Bei identischer Lookup-Präzision benötigt der Partial Index in diesem Datensatz damit rund 19,9 % weniger Speicher. Die einmalig gemessenen Erstellungsdauern betragen rund 478 ms beziehungsweise 384 ms. Sie werden nur ergänzend berichtet und nicht als empirischer Nachweis geringerer Write- oder Update-Kosten verwendet.

Der Speichervergleich bezieht sich ausschließlich auf die im Referenzlauf beobachteten Indexgrößen. Er isoliert nicht mögliche Effekte anderer Datentypen, Verteilungen, Kompressionseinstellungen oder MongoDB-Versionen.

**H4 wird durch den Referenzlauf unterstützt.**

![Vollständiger und partieller Produkt-ID-Index](../../artifacts/runs/2026-07-24_125640_942965_seminar_0ef8d0a0/charts/partial_index_vergleich.svg)

*Abbildung: Lookup-Präzision und Speicherbedarf der beiden Produkt-ID-Indexe. Eigene Darstellung auf Grundlage des Referenzlaufs `2026-07-24_125640_942965_seminar_0ef8d0a0`.*
