import base64
import os
import re
from datetime import datetime
import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

EVIDENCIAS_DIR = os.path.join(os.path.dirname(__file__), "evidencias")
os.makedirs(EVIDENCIAS_DIR, exist_ok=True)


def sanitize_filename(name: str) -> str:
    return re.sub(r"[^a-zA-Z0-9_-]+", "_", name).strip("_")


@pytest.fixture
def driver(request):
    options = Options()

    # Configurar Brave Browser como navegador principal
    brave_paths = [
        r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe",
        r"C:\Program Files (x86)\BraveSoftware\Brave-Browser\Application\brave.exe",
        os.path.expandvars(r"%LOCALAPPDATA%\BraveSoftware\Brave-Browser\Application\brave.exe"),
    ]
    for path in brave_paths:
        if os.path.exists(path):
            options.binary_location = path
            break

    if os.getenv("HEADLESS", "0") == "1":
        options.add_argument("--headless=new")
    options.add_argument("--window-size=1440,900")
    options.add_argument("--ignore-certificate-errors")
    options.add_argument("--allow-insecure-localhost")
    options.add_argument("--disable-features=HttpsUpgrades,HttpsFirstBalancedModeAutoEnable,BraveHttpsByDefault")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_experimental_option(
        "prefs",
        {
            "profile.default_content_setting_values.geolocation": 1,
        },
    )

    browser = webdriver.Chrome(options=options)
    browser.implicitly_wait(5)

    browser.execute_cdp_cmd(
        "Browser.grantPermissions",
        {"permissions": ["geolocation"]},
    )
    browser.execute_cdp_cmd(
        "Emulation.setGeolocationOverride",
        {"latitude": 18.4861, "longitude": -69.9312, "accuracy": 50},
    )

    request.node._driver = browser
    request.node._step_extras = []
    yield browser
    browser.quit()


def capture_step(driver, scenario_id: str, step_name: str, extra_list: list | None = None):
    """Guarda captura PNG en evidencias/ y la incrusta en el reporte HTML."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    fname = f"{sanitize_filename(scenario_id)}_{sanitize_filename(step_name)}_{timestamp}.png"
    fpath = os.path.join(EVIDENCIAS_DIR, fname)
    driver.save_screenshot(fpath)
    print(f"\n[SCREENSHOT GUARDADO] -> {fpath}")

    if extra_list is not None:
        try:
            from pytest_html import extras
            with open(fpath, "rb") as img_file:
                encoded = base64.b64encode(img_file.read()).decode("ascii")
            extra_list.append(extras.image(encoded, mime_type="image/png"))
        except Exception:
            pass
    return fpath


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    extras_list = getattr(report, "extras", [])

    if report.when == "call" and hasattr(item, "_driver"):
        if report.passed:
            # Guarda screenshot dedicado cuando la prueba PASA
            capture_step(item._driver, item.name, "PASSED_EVIDENCIA", extras_list)
        else:
            capture_step(item._driver, item.name, "FAILED_EVIDENCIA", extras_list)
        report.extras = extras_list


def pytest_html_report_title(report):
    report.title = "Reporte de Pruebas Automatizadas Selenium (Brave) - Proyecto XFood (Programación III)"
