# Runs the PlatformIO copy kept for ADV Max on Windows, so other projects keep their own version.
# Usage from this folder: .\pio.ps1 run -e advmax
$env:PLATFORMIO_CORE_DIR = "$env:USERPROFILE\.platformio-advmax"
& "$env:PLATFORMIO_CORE_DIR\penv\Scripts\pio.exe" @args
exit $LASTEXITCODE
