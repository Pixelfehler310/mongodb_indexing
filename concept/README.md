# MongoDB Indexing Benchmark Concept

This folder turns the rough specification into an implementation-ready concept for a practical MongoDB benchmark project. The goal is not to write the seminar paper here, but to prepare a runnable, test-driven project that can generate empirical evidence, charts, and report-ready artifacts.

## Document Map

1. [Project Concept](01_project_concept.md)  
   Defines the practical product: what will be built, who uses it, what counts as success, and which rough-spec gaps must be handled during implementation.

2. [Multi-Phase Roadmap](02_multi_phase_roadmap.md)  
   Breaks the work into phases with deliverables, tests, run commands, and exit criteria.

3. [Architecture and Data Contracts](03_architecture_and_data_contracts.md)  
   Describes the planned Python package structure, Docker setup, dataset schema, index contracts, scenario contracts, and artifact layout.

4. [TDD and Quality Strategy](04_tdd_quality_strategy.md)  
   Defines how to build the project test-first with unit, integration, end-to-end, benchmark sanity, and visualization tests.

5. [Benchmark Run Profiles](05_benchmark_run_profiles.md)  
   Defines use-case optimized runs: smoke, development, seminar, full, and CI.

6. [Visualization and Reporting](06_visualization_reporting.md)  
   Defines the chart set, generated files, dashboard/report outputs, and validation rules for visual artifacts.

7. [Acceptance, Risks, and Open Questions](07_acceptance_risks_open_questions.md)  
   Tracks final done criteria, benchmark risks, and decisions to settle before coding.

## Practical Target

The later project should be runnable through a small set of commands:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e .[dev,visual]
docker compose up -d mongo
python -m mongodb_indexing_lab test-connection
python -m mongodb_indexing_lab benchmark --profile smoke
python -m mongodb_indexing_lab visualize --latest
```

The implementation should also provide convenience scripts for repeatable use:

```powershell
.\scripts\run.ps1 test
.\scripts\run.ps1 mongo-up
.\scripts\run.ps1 benchmark smoke
.\scripts\run.ps1 visualize latest
```

## Planned Output Shape

Every benchmark run should create a timestamped artifact folder:

```text
artifacts/
  runs/
    2026-06-17_1530_smoke/
      manifest.json
      raw_explain/
      metrics/
        results.csv
        results.json
      charts/
        laufzeit_uebersicht.png
        single_field_effizienz.svg
        esr_vergleich.svg
        multikey_selektivitaet.svg
        partial_index_vergleich.svg
      report/
        summary.md
        dashboard.html
```

The artifact set must be suitable for both development feedback and seminar-paper evidence: raw explain JSON for traceability, normalized CSV/JSON for analysis, static charts for the paper, and an HTML dashboard for quick visual inspection.

## Guiding Implementation Principles

- Prefer reproducibility over impressive raw numbers.
- Use deterministic data generation with configurable random seeds.
- Assert behavior using stable metrics such as `totalDocsExamined`, `totalKeysExamined`, winning plan stages, and sort-stage presence.
- Treat wall-clock execution time as important but noisy; summarize with median, min, max, and optional percentiles.
- Make every major behavior accessible through a CLI command.
- Keep generated benchmark artifacts outside source control except for tiny fixtures and documented examples.
