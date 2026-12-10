$ErrorActionPreference = "Stop"
Write-Host "=== Iniciando Suite Automatizada Selenium para XFood ===" -ForegroundColor Cyan

if (!(Test-Path ".venv")) {
    python -m venv .venv
}
.\.venv\Scripts\Activate.ps1
pip install -q -r requirements.txt

$env:XFOOD_BASE_URL = "https://localhost:3000"
$env:HEADLESS = "0"   # Cambia a "1" para ejecución sin ventana visual

pytest tests/test_xfood_e2e.py `
  --html=reportes/Reporte_Pruebas_Selenium_XFood.html `
  --self-contained-html `
  -v

Write-Host "=== Ejecucion finalizada ===" -ForegroundColor Green
Write-Host "Reporte HTML generado en: reportes/Reporte_Pruebas_Selenium_XFood.html"
Write-Host "Capturas por escenario en: evidencias/"
