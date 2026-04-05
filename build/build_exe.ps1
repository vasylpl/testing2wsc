param(
    [string]$PythonExe = "python",
    [string]$EntryPoint = "soccer_game.py",
    [string]$IconPath = "assets/game_icon.ico",
    [string]$AppName = "SoccerOOPProject"
)

$root = Split-Path -Parent $PSScriptRoot

if ($PythonExe -eq "python") {
    $venvPython = Join-Path $root ".venv/Scripts/python.exe"
    if (Test-Path $venvPython) {
        $PythonExe = $venvPython
    }
}

Push-Location $root

$args = @(
    "-m", "PyInstaller",
    "--noconfirm",
    "--onefile",
    "--windowed",
    "--name", $AppName
)

if (Test-Path $IconPath) {
    $args += @("--icon", $IconPath)
} else {
    Write-Host "Icon not found at $IconPath. Building without custom icon."
}

$args += @(
    "--add-data", "spain_real-madrid_256x256.football-logos.cc.png;.",
    "--add-data", "spain_barcelona_256x256.football-logos.cc.png;.",
    "--add-data", "england_manchester-city_256x256.football-logos.cc.png;.",
    "--add-data", "england_arsenal_64x64.football-logos.cc.png;.",
    "--add-data", "italy_inter_256x256.football-logos.cc.png;.",
    "--add-data", "germany_bayern-munchen_256x256.football-logos.cc.png;.",
    "--add-data", "germany_borussia-dortmund_256x256.football-logos.cc.png;.",
    "--add-data", "france_paris-saint-germain_256x256.football-logos.cc.png;.",
    "--add-data", "france_marseille_256x256.football-logos.cc.png;.",
    $EntryPoint
)

& $PythonExe @args
Pop-Location
