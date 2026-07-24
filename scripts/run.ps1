param(
    [Parameter(Position = 0)]
    [string]$Command,

    [Parameter(Position = 1)]
    [string]$Argument
)

function Invoke-DockerCompose {
    param([Parameter(ValueFromRemainingArguments = $true)][string[]]$ComposeArgs)
    if (Get-Command docker-compose -ErrorAction SilentlyContinue) {
        & docker-compose @ComposeArgs
    }
    else {
        & docker compose @ComposeArgs
    }
}

switch ($Command) {
    "setup" {
        python -m venv .venv
        .\.venv\Scripts\python -m pip install --upgrade pip
        .\.venv\Scripts\python -m pip install -e .[dev,all]
    }
    "mongo-up" {
        Invoke-DockerCompose up -d mongo
    }
    "mongo-benchmark-up" {
        Invoke-DockerCompose -f docker-compose.yml -f docker-compose.benchmark.yml up -d mongo
    }
    "mongo-down" {
        Invoke-DockerCompose down
    }
    "test" {
        .\.venv\Scripts\python -m pytest tests/unit
    }
    "smoke" {
        .\.venv\Scripts\python -m mongodb_indexing_lab benchmark --profile smoke
    }
    "benchmark" {
        if (-not $Argument) { throw "Provide a profile name." }
        $previousCpuLimit = $env:MONGODB_INDEXING_DOCKER_CPU_LIMIT
        $previousMemoryLimit = $env:MONGODB_INDEXING_DOCKER_MEMORY_LIMIT_MB
        try {
            if ($Argument -in @("seminar", "full")) {
                $env:MONGODB_INDEXING_DOCKER_CPU_LIMIT = "2.0"
                $env:MONGODB_INDEXING_DOCKER_MEMORY_LIMIT_MB = "2048"
            }
            .\.venv\Scripts\python -m mongodb_indexing_lab benchmark --profile $Argument
        }
        finally {
            $env:MONGODB_INDEXING_DOCKER_CPU_LIMIT = $previousCpuLimit
            $env:MONGODB_INDEXING_DOCKER_MEMORY_LIMIT_MB = $previousMemoryLimit
        }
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
        throw "Supported commands: setup, mongo-up, mongo-benchmark-up, mongo-down, test, smoke, benchmark, visualize"
    }
}
