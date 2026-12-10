# Suite de Pruebas Automatizadas E2E - XFood (Selenium + Pytest-HTML)
**Autor:** Michael Rodriguez Nova  
**Matrícula:** 2025-1983  
**Asignatura:** Programación III  

## Estructura de carpetas
- `tests/test_xfood_e2e.py`: Casos de prueba automatizados en Selenium WebDriver cubriendo HU-01 a HU-10 (escenarios de aceptación y rechazo).
- `conftest.py`: Configuración de Chrome WebDriver, permisos de geolocalización y captura automática de pantalla por escenario.
- `evidencias/`: Capturas PNG generadas paso a paso y al finalizar cada caso de prueba.
- `reportes/Reporte_Pruebas_Selenium_XFood.html`: Reporte HTML autocontenido con resultados y capturas incrustadas.
- `run_selenium_tests.ps1`: Script de ejecución directa en Windows PowerShell.

## Cómo ejecutar las pruebas
1. En una terminal, levanta la aplicación XFood desde la raíz del proyecto:
   ```powershell
   .\scripts\Start-XFood.ps1
   ```
2. En otra terminal, entra a `xfood_selenium_qa` y ejecuta:
   ```powershell
   .\run_selenium_tests.ps1
   ```
3. Abre `reportes/Reporte_Pruebas_Selenium_XFood.html` en tu navegador y sube la carpeta `xfood_selenium_qa` a tu repositorio de GitHub o Azure DevOps.
