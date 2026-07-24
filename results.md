# Ergebnisinterpretation des finalen Seminarlaufs

Diese Datei fasst den finalen Benchmark-Run
`2026-07-24_125640_942965_seminar_0ef8d0a0` zusammen. Die Zahlen stammen aus
`explain("executionStats")` und den während des Indexaufbaus erhobenen
Indexgrößen. Der Run umfasst 180 Messzeilen:

- 10.000, 100.000 und 500.000 Dokumente
- zwei Warmups vor jeder Strategie
- fünf gemessene Wiederholungen
- zwölf fokussierte Szenario-Strategie-Paare
- MongoDB 8.2.11 mit deklarierten Limits von 2 CPUs und 2 GB RAM

Die Laufzeit wird als Median berichtet. Sie wird nicht isoliert interpretiert,
sondern gemeinsam mit `totalDocsExamined`, `totalKeysExamined`, `nReturned`,
den Planstufen und – beim Partial-Index-Vergleich – der Indexgröße.

## Hypothesenübersicht

| Hypothese | Ergebnis | Wichtigste Evidenz bei 500.000 Dokumenten |
| --- | --- | --- |
| H1: Single-Field-Index reduziert den Suchaufwand | unterstützt | 500.000 vs. 90.288 untersuchte Dokumente |
| H2: ESR-Reihenfolge verbessert den Compound-Zugriff | unterstützt | 500.000 vs. 71.564 untersuchte Keys |
| H3: Multikey-Nutzen hängt von der Selektivität ab | unterstützt | `outdoor` mit 53,9 % langsamer; `limited` mit 19,9 % schneller |
| H4: Partial Index bleibt präzise und ist kleiner | unterstützt | 1 Key/1 Dokument und rund 19,9 % kleiner als der vollständige Index |

„Unterstützt“ bedeutet, dass die vorher festgelegten Beobachtungskriterien in
diesem kontrollierten Run erfüllt wurden. Es handelt sich nicht um einen
allgemeingültigen Beweis für alle MongoDB-Workloads.

## Szenario A: Kategoriefilter

Query:

```javascript
{ category: "Sports" }
```

Verglichen werden `baseline_none` und `single_category`.

| Skala | Baseline Zeit | Single Field Zeit | Baseline Docs | Single Field Docs |
| --- | ---: | ---: | ---: | ---: |
| 10.000 | 1 ms | 1 ms | 10.000 | 1.861 |
| 100.000 | 17 ms | 10 ms | 100.000 | 18.193 |
| 500.000 | 80 ms | 50 ms | 500.000 | 90.288 |

Der Single-Field-Index verwendet `IXSCAN` und untersucht nur Dokumente der
gesuchten Kategorie. Das Verhältnis `docsExamined/nReturned` fällt auf 1,0.
Bei 500.000 Dokumenten sinkt die strukturelle Arbeit um rund 81,9 % und der
beobachtete Laufzeitmedian um 37,5 %. H1 wird damit unterstützt.

## Szenario B: Shopfilter und Sortierung

Query:

```javascript
{ category: "Electronics", isActive: true }
```

Sortierung:

```javascript
{ price: -1 }
```

Verglichen werden Baseline, der absichtlich ungünstige Index
`{price: -1, category: 1, isActive: 1}` und der ESR-orientierte Index
`{category: 1, isActive: 1, price: -1}`.

| Strategie bei 500.000 Dokumenten | Median | Docs | Keys | explizite Sort-Stage |
| --- | ---: | ---: | ---: | --- |
| Baseline | 116 ms | 500.000 | 0 | ja |
| Compound, Sort zuerst | 642 ms | 500.000 | 500.000 | nein |
| Compound nach ESR | 76 ms | 71.564 | 71.564 | nein |

Der ungünstige Compound-Index widerlegt die vereinfachte Annahme, ein
verwendeter Index sei automatisch vorteilhaft. Er stellt zwar die Sortierung
bereit, kann den relevanten Schlüsselbereich wegen des führenden Preisfeldes
aber nicht präzise eingrenzen. Dadurch verarbeitet er alle Keys und Dokumente
und ist deutlich langsamer als der Collection Scan.

Der ESR-Index beschränkt den Zugriff auf die 71.564 tatsächlich
zurückgegebenen Dokumente und vermeidet gleichzeitig die Sort-Stage. H2 wird
unterstützt.

## Szenario C: Multikey-Index und Selektivität

Der Multikey-Index `{tags: 1}` wird mit zwei Queryvarianten untersucht:

- `outdoor`: 269.504 Treffer beziehungsweise 53,9 % der Collection
- `limited`: 99.602 Treffer beziehungsweise 19,9 % der Collection

| Variante bei 500.000 Dokumenten | Baseline | Multikey | Baseline Docs | Multikey Docs |
| --- | ---: | ---: | ---: | ---: |
| `outdoor` | 109 ms | 144 ms | 500.000 | 269.504 |
| `limited` | 114 ms | 59 ms | 500.000 | 99.602 |

In beiden Varianten nutzt MongoDB den Multikey-Index korrekt und reduziert
die untersuchten Dokumente auf die Treffermenge. Der zeitliche Effekt ist
jedoch gegensätzlich:

- Beim häufigen Tag überwiegen die Kosten von Indexdurchlauf und Dokumentzugriff.
- Beim selektiveren Tag halbiert sich der Laufzeitmedian.

Damit trennt der Versuch Indexnutzung und praktischen Laufzeitnutzen sauber.
H3 wird unterstützt.

## Szenario D: Vollständiger und partieller Produkt-ID-Index

Query:

```javascript
{ productId: <aktive ID>, isActive: true }
```

Verglichen werden Baseline, ein vollständiger `productId`-Index und ein
partieller `productId`-Index mit `{isActive: true}`.

| Strategie bei 500.000 Dokumenten | Median | Docs | Keys | Indexgröße |
| --- | ---: | ---: | ---: | ---: |
| Baseline | 101 ms | 500.000 | 0 | – |
| Vollständiger Index | <1 ms | 1 | 1 | 21,56 MiB |
| Partial Index | <1 ms | 1 | 1 | 17,27 MiB |

Beide Indizes liefern einen nahezu idealen Punktzugriff mit einem Key, einem
Dokument und einem Ergebnis. Der Partial Index ist zusätzlich rund 19,9 %
kleiner. Seine gemessene Erstellungsdauer lag bei rund 384 ms gegenüber rund
478 ms für den vollständigen Index; diese einzelne Build-Messung wird nur
ergänzend und nicht als allgemeine Write-Performance-Aussage verwendet. H4
wird unterstützt.

## Gesamtergebnis

Der Benchmark stützt die zentrale Forschungsfrage:

> Die Wirkung eines MongoDB-Indexes hängt nicht allein von seiner Existenz ab,
> sondern von der Passung zwischen Query Shape, Feldreihenfolge und
> Selektivität.

Die überzeugendsten Belege sind die strukturellen Veränderungen:

- `COLLSCAN` wird bei passenden Strategien durch `IXSCAN` ersetzt.
- Gute Indizes bringen `docsExamined/nReturned` nahe 1.
- Die ESR-Reihenfolge vermeidet unnötige Key- und Dokumentarbeit.
- Geringe Selektivität kann einen technisch korrekten Index zeitlich
  unattraktiv machen.
- Der Partial Index erreicht denselben präzisen Lookup mit geringerem
  Speicherbedarf.

## Grenzen

- Synthetischer E-Commerce-Datensatz statt Produktionsdaten.
- Einzelne MongoDB-Instanz ohne Replikation oder Sharding.
- Lokale Docker-Umgebung; Zeitwerte bleiben hostabhängig.
- Fünf Wiederholungen beschreiben den Run, bilden aber keine umfassende
  statistische Absicherung.
- Write-/Update-Workloads wurden bewusst nicht untersucht.
- Die gemessene Indexerstellungsdauer ist eine ergänzende Beobachtung und kein
  vollständiger Wartungskostenbenchmark.

Die vollständigen Artefakte liegen unter
`artifacts/runs/2026-07-24_125640_942965_seminar_0ef8d0a0/`.
