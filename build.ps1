$ErrorActionPreference='Stop'
$python='.venv\Scripts\python.exe'
& $python -m PyInstaller --clean --noconfirm --windowed --onedir --name StremioFilters --add-data 'filters.js;.' --add-data 'VERSION;.' --add-data 'public.key;.' launcher.py
if ($LASTEXITCODE) {throw 'PyInstaller'}
$compiler="$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe"
if (!(Test-Path $compiler)) {$compiler="${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe"}
& $compiler /Qp setup.iss
if ($LASTEXITCODE) {throw 'Inno Setup'}
