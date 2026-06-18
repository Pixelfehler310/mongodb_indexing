param(
    [Parameter(Position = 0)]
    [string]$Command,

    [Parameter(Position = 1)]
    [string]$Argument
)

switch ($Command) {
    "setup" {
        python -m venv .venv
        .\.venv\Scripts\python -m pip install --upgrade pip
        .\.venv\Scripts\python -m pip install -e .[dev,all]
    }
    "mongo-up" {
        docker compose up -d mongo
    }
    "mongo-down" {
        docker compose down
    }
    "test" {
        .\.venv\Scripts\python -m pytest tests/unit
    }
    "smoke" {
        .\.venv\Scripts\python -m mongodb_indexing_lab benchmark --profile smoke
    }
    "benchmark" {
        if (-not $Argument) { throw "Provide a profile name." }
        .\.venv\Scripts\python -m mongodb_indexing_lab benchmark --profile $Argument
    }
    "visualize" {
        if ($Argument -eq "latest") {
            .\.venv\Scripts\python -m mongodb_indexing_lab visualize --latest
        }
        elseif ($Argument) {
            .\.venv\Scripts\python -m mongodb_indexing_lab visualize --run-id $Argument
        }
        else {
            throw "Provide 'latest' or a run id."
        }
    }
    default {
        throw "Supported commands: setup, mongo-up, mongo-down, test, smoke, benchmark, visualize"
    }
}
