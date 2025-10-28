param (
    [switch]$api,
    [switch]$apissl,
    [switch]$install,
    [switch]$format,
    [switch]$lint,
    [switch]$security,
    [switch]$audit,
    [switch]$test,
    [switch]$precommit,
    [switch]$setup,
    [switch]$help
)
$ErrorActionPreference = "Stop"

function Execute-Action {
    param (
        [string]$action
    )
    Write-Host "$action..."
    switch ($action) {
        "install" { pip install -r requirements.txt }
        "format" { black src/ }
        "lint" { ruff check src/ }
        "security" { bandit -r src/ }
        "audit" { pip-audit -r requirements.txt }
        "test" { pytest tests/ -vv }
        "api" { uvicorn src.main:app --reload --forwarded-allow-ips "127.0.0.1"}
        "apissl" { uvicorn --app-dir src api.main:run --reload --host 0.0.0.0 --port 443 --ssl-keyfile=key.pem --ssl-certfile=cert.pem }
    }
}

if ($help){
    Write-Host (
        @(
            "Usage:",
            "-api           Run the fastapi version of the app.",
            "-apissl        Run the fastapi version of the app with SSl certificates.",
            "-install       Installs dependencies",
            "-format        Format the code with black.",
            "-lint          Lint the code with ruff.",
            "-security      Check code security with bandit.",
            "-audit         Check dependencies vulnerabilities with pip-audit.",
            "-test          Run unit tests with pytest",
            "-precommit     Run format, lint, security, audit and test"
            "-setup         Run install, format, lint, security, audit and test.",
            "-help          Show this help message."
            "",
            "Example: .\\run.ps1 -api"
        ) -join [Environment]::NewLine
    )
    exit 0
}

if ($api) { Execute-Action -action "api"; exit }
if ($apissl) { Execute-Action -action "apissl"; exit }
if ($install) { Execute-Action -action "install"; exit }
if ($format) { Execute-Action -action "format"; exit }
if ($lint) { Execute-Action -action "lint"; exit }
if ($security) { Execute-Action -action "security"; exit }
if ($audit) { Execute-Action -action "audit"; exit }
if ($test) { Execute-Action -action "test"; exit }
if ($precommit) { 
    "format", "lint", "security", "audit", "test" | ForEach-Object { Execute-Action -action $_ }
    exit
}
if ($setup) { 
    "install", "format", "lint", "security", "audit", "test" | ForEach-Object { Execute-Action -action $_ }
    exit
}