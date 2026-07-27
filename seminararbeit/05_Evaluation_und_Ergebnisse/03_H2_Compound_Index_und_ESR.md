# 5.3 H2: Feldreihenfolge bei Compound-Indexes

Das zweite Szenario filtert aktive Elektronikprodukte und sortiert sie absteigend nach Preis. Bei 500.000 Dokumenten untersucht die Baseline die gesamte Collection, benötigt eine explizite Sort-Stage und erreicht einen Median von 116 ms. Der absichtlich ungünstige Index `{price: -1, category: 1, isActive: 1}` vermeidet zwar diese Sort-Stage, verarbeitet jedoch 500.000 Indexschlüssel und 500.000 Dokumente. Mit 642 ms ist er in diesem Szenario deutlich langsamer als der Collection Scan.

Der ESR-orientierte Index `{category: 1, isActive: 1, price: -1}` untersucht dagegen jeweils 71.564 Schlüssel und Dokumente, genau so viele wie zurückgegeben werden. Gleichzeitig entfällt die explizite Sortierung; der Laufzeitmedian beträgt 76 ms. Das Ergebnis entspricht dem in Abschnitt 2.4 beschriebenen Prinzip, Equality-Felder vor dem Sortierfeld anzuordnen, damit der Index sowohl den Suchbereich eingrenzen als auch die Ergebnisordnung bereitstellen kann. <!-- UNCHECKED: MongoDB Inc., The ESR (Equality, Sort, Range) Guideline, 2026 -->

Auch die Streuung unterscheidet sich: Der Interquartilsabstand beträgt 2 ms für die Baseline, 21 ms für den Sort-first-Index und 4 ms für den ESR-Index. Der deutliche Nachteil des ungünstigen Indexes beruht daher nicht nur auf einer einzelnen Wiederholung.

**H2 wird durch den Referenzlauf unterstützt.**

![Vergleich der Compound-Index-Reihenfolgen](../../artifacts/runs/2026-07-24_125640_942965_seminar_0ef8d0a0/charts/esr_vergleich.svg)

*Abbildung: Vergleich von Baseline, Sort-first-Index und ESR-Index. Eigene Darstellung auf Grundlage des Referenzlaufs `2026-07-24_125640_942965_seminar_0ef8d0a0`.*
