# 5.6 Verdichtete Hypothesenübersicht

| Hypothese | Strukturelle Hauptevidenz bei 500.000 Dokumenten | Laufzeitbeobachtung | Urteil |
| --- | --- | --- | --- |
| H1 | 500.000 gegenüber 90.288 untersuchten Dokumenten | 80 gegenüber 50 ms | unterstützt |
| H2 | 500.000 gegenüber 71.564 untersuchten Keys und Dokumenten beim Sort-first-/ESR-Vergleich | 642 gegenüber 76 ms; Baseline 116 ms | unterstützt |
| H3 | 269.504 beziehungsweise 99.602 untersuchte Dokumente mit Multikey-Index | `outdoor` langsamer, `limited` schneller als Baseline | unterstützt |
| H4 | Full und Partial Index jeweils ein Key, ein Dokument und ein Ergebnis; Partial Index 19,9 % kleiner | beide Mediane unter 1 ms | unterstützt |

*Tabelle: Verdichtete Bewertung von H1 bis H4. Eigene Darstellung auf Grundlage des Referenzlaufs `2026-07-24_125640_942965_seminar_0ef8d0a0`.*

Über alle Szenarien hinweg bestimmt nicht die bloße Existenz eines Indexes den beobachteten Nutzen. Entscheidend ist seine Passung zur Query Shape, zur Feldreihenfolge und zur Datenverteilung. Die allgemeine Laufzeitübersicht bleibt deshalb eine ergänzende Abbildung für den Anhang; die hypothesenspezifischen Darstellungen zeigen die belastbareren Strukturmetriken unmittelbar am jeweiligen Befund.

H1 und H2 verbinden einen geringeren strukturellen Aufwand mit niedrigeren Medianen. H3 markiert die zentrale Ausnahme: Obwohl der Multikey-Index in beiden Varianten die untersuchte Dokumentmenge reduziert, ist nur die selektivere Abfrage schneller. H4 zeigt schließlich, dass sich der Nutzen einer Strategie auch im Speicherbedarf und nicht ausschließlich in der Query-Laufzeit ausdrücken kann.
