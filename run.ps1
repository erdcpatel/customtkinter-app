$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $scriptDir

# 1. Activate virtual environment if available
if (Test-Path "$scriptDir\.venv\Scripts\Activate.ps1") {
    & "$scriptDir\.venv\Scripts\Activate.ps1"
} elseif (Test-Path "$scriptDir\venv\Scripts\Activate.ps1") {
    & "$scriptDir\venv\Scripts\Activate.ps1"
}

# 2. Run Main Application
python "$scriptDir\main.py" @args
