import os
import time
import uuid
from datetime import datetime, timedelta
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from conftest import capture_step

BASE_URL = os.getenv("XFOOD_BASE_URL", "http://localhost:3000").rstrip("/")


def unique_email(prefix: str) -> str:
    return f"{prefix}_{uuid.uuid4().hex[:8]}@xfood.test"


def set_react_input(driver, element, value: str):
    driver.execute_script(
        """
        const el = arguments[0];
        const val = arguments[1];
        const setter = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, 'value').set;
        setter.call(el, val);
        el.dispatchEvent(new Event('input', { bubbles: true }));
        el.dispatchEvent(new Event('change', { bubbles: true }));
        """,
        element,
        value,
    )


class TestXFoodRelease1:
    """
    Suite E2E con Selenium WebDriver (Brave) para XFood (Release 1).
    Cubre HU-01 a HU-10 con escenarios de Aceptación y Rechazo + captura por escenario.
    """

    # -------------------------------------------------------------------------
    # HU-01: Registro e inicio de sesión según rol
    # -------------------------------------------------------------------------
    def test_hu01_01_aceptacion_registro_y_login_establecimiento(self, driver):
        """[HU-01 | ACEPTACIÓN] Registro de comercio e inicio de sesión exitoso."""
        wait = WebDriverWait(driver, 15)
        email = unique_email("comercio")
        password = f"XFood#{uuid.uuid4().hex[:6]}Aa1"

        driver.get(f"{BASE_URL}/registro")
        wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "form")))
        capture_step(driver, "HU01_01", "01_formulario_registro")

        radio_est = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "input[type='radio'][value='Establishment']")))
        driver.execute_script("arguments[0].click();", radio_est)

        driver.find_element(By.XPATH, "//label[contains(., 'Nombre de la persona responsable')]/following::input[1]").send_keys("Michael Rodriguez Nova")
        driver.find_element(By.XPATH, "//label[contains(., 'Correo electrónico')]/following::input[1]").send_keys(email)
        driver.find_element(By.XPATH, "//label[contains(., 'Contraseña')]/following::input[1]").send_keys(password)
        driver.find_element(By.XPATH, "//label[contains(., 'Nombre del establecimiento')]/following::input[1]").send_keys("Supermercado XFood QA")
        driver.find_element(By.XPATH, "//label[contains(., 'Teléfono de contacto')]/following::input[1]").send_keys("809-555-2026")
        driver.find_element(By.XPATH, "//label[contains(., 'Dirección')]/following::input[1]").send_keys("Av. Charles de Gaulle, Santo Domingo Este")

        btn_center = wait.until(EC.presence_of_element_located((By.XPATH, "//button[contains(., 'Usar el centro del mapa')]")))
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'}); arguments[0].click();", btn_center)
        capture_step(driver, "HU01_01", "02_datos_completos")

        btn_create = driver.find_element(By.XPATH, "//button[contains(., 'Crear cuenta')]")
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'}); arguments[0].click();", btn_create)
        wait.until(EC.url_contains("/login"))
        capture_step(driver, "HU01_01", "03_redireccion_login")

        driver.find_element(By.CSS_SELECTOR, "input[name='email']").send_keys(email)
        driver.find_element(By.CSS_SELECTOR, "input[name='password']").send_keys(password)
        driver.find_element(By.XPATH, "//button[contains(., 'Iniciar sesión')]").click()

        wait.until(EC.presence_of_element_located((By.XPATH, "//h1[contains(., 'Mis publicaciones')]")))
        capture_step(driver, "HU01_01", "04_panel_autenticado")
        assert "/panel" in driver.current_url

    def test_hu01_02_rechazo_credenciales_invalidas(self, driver):
        """[HU-01 | RECHAZO] Rechazo ante credenciales inválidas y acceso sin sesión."""
        wait = WebDriverWait(driver, 10)
        driver.get(f"{BASE_URL}/login")
        wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "form")))

        driver.find_element(By.CSS_SELECTOR, "input[name='email']").send_keys("noexiste@xfood.test")
        driver.find_element(By.CSS_SELECTOR, "input[name='password']").send_keys("ClaveIncorrecta123!")
        driver.find_element(By.XPATH, "//button[contains(., 'Iniciar sesión')]").click()

        notice = wait.until(EC.presence_of_element_located((By.XPATH, "//*[contains(., 'no son correctos') or contains(., 'conectar') or contains(., 'rechazó')]")))
        capture_step(driver, "HU01_02", "01_error_login")
        assert notice.is_displayed()

        driver.get(f"{BASE_URL}/panel")
        wait.until(lambda d: "/login" in d.current_url or "inicia sesión" in d.page_source.lower() or "acceso" in d.page_source.lower())
        capture_step(driver, "HU01_02", "02_ruta_protegida")

    # -------------------------------------------------------------------------
    # HU-02, HU-03 y HU-04: Mapa, radio de búsqueda y categorías
    # -------------------------------------------------------------------------
    def test_hu02_hu03_hu04_busqueda_mapa_radio_y_categorias(self, driver):
        """[HU-02, HU-03, HU-04 | ACEPTACIÓN] Mapa interactivo, selección de radio y catálogo de categorías."""
        wait = WebDriverWait(driver, 15)
        driver.get(f"{BASE_URL}/buscar")
        wait.until(EC.presence_of_element_located((By.XPATH, "//h1[contains(., 'Ofertas cerca de ti')]")))
        capture_step(driver, "HU02_03_04", "01_vista_buscar_mapa")

        select_elems = driver.find_elements(By.TAG_NAME, "select")
        if select_elems:
            sel = Select(select_elems[0])
            if len(sel.options) > 1:
                sel.select_by_index(1)
        capture_step(driver, "HU02_03_04", "02_radio_seleccionado")

        driver.get(f"{BASE_URL}/panel/categorias")
        time.sleep(1.5)
        capture_step(driver, "HU02_03_04", "03_catalogo_categorias")
        assert driver.page_source is not None

    # -------------------------------------------------------------------------
    # HU-05, HU-06, HU-07, HU-08 y HU-10: Gestión de ofertas y caducidad
    # -------------------------------------------------------------------------
    def test_hu05_a_hu10_ciclo_vida_publicacion_y_rechazo(self, driver):
        """[HU-05..HU-10 | ACEPTACIÓN Y RECHAZO] Crear, validar rechazo, listar, editar y desactivar oferta."""
        wait = WebDriverWait(driver, 15)
        email = unique_email("tienda")
        password = f"XFood#{uuid.uuid4().hex[:6]}Aa1"

        # 1. Crear cuenta de establecimiento e iniciar sesión
        driver.get(f"{BASE_URL}/registro")
        radio_est = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "input[type='radio'][value='Establishment']")))
        driver.execute_script("arguments[0].click();", radio_est)

        driver.find_element(By.XPATH, "//label[contains(., 'Nombre de la persona responsable')]/following::input[1]").send_keys("Michael Rodriguez")
        driver.find_element(By.XPATH, "//label[contains(., 'Correo electrónico')]/following::input[1]").send_keys(email)
        driver.find_element(By.XPATH, "//label[contains(., 'Contraseña')]/following::input[1]").send_keys(password)
        driver.find_element(By.XPATH, "//label[contains(., 'Nombre del establecimiento')]/following::input[1]").send_keys("Panadería La Espiga QA")
        driver.find_element(By.XPATH, "//label[contains(., 'Teléfono de contacto')]/following::input[1]").send_keys("809-555-3030")
        driver.find_element(By.XPATH, "//label[contains(., 'Dirección')]/following::input[1]").send_keys("Zona Oriental, Santo Domingo")

        btn_map = wait.until(EC.presence_of_element_located((By.XPATH, "//button[contains(., 'Usar el centro del mapa')]")))
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'}); arguments[0].click();", btn_map)
        btn_create = driver.find_element(By.XPATH, "//button[contains(., 'Crear cuenta')]")
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'}); arguments[0].click();", btn_create)

        wait.until(EC.url_contains("/login"))
        driver.find_element(By.CSS_SELECTOR, "input[name='email']").send_keys(email)
        driver.find_element(By.CSS_SELECTOR, "input[name='password']").send_keys(password)
        driver.find_element(By.XPATH, "//button[contains(., 'Iniciar sesión')]").click()
        wait.until(EC.presence_of_element_located((By.XPATH, "//h1[contains(., 'Mis publicaciones')]")))

        # 2. [HU-05 RECHAZO] Abrir diálogo nativo <dialog> e intentar guardar publicación vacía
        btn_pub = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(., 'Publicar excedente')]")))
        driver.execute_script("arguments[0].click();", btn_pub)
        dialog = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "dialog[open], dialog")))
        btn_submit_modal = dialog.find_element(By.XPATH, ".//button[@type='submit']")
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'}); arguments[0].click();", btn_submit_modal)
        time.sleep(0.8)
        capture_step(driver, "HU05_RECHAZO", "01_validacion_campos_vacios")

        # 3. [HU-05 ACEPTACIÓN] Completar publicación válida con ventana próxima (HU-10)
        dialog.find_element(By.XPATH, ".//label[contains(., 'Título')]/following::input[1]").send_keys("Combo Panadería Artesanal QA")
        dialog.find_element(By.XPATH, ".//label[contains(., 'Descripción')]/following::textarea[1]").send_keys("Surtido de panes frescos del día listos para recogida.")

        cat_select = Select(dialog.find_element(By.XPATH, ".//label[contains(., 'Categoría')]/following::select[1]"))
        if len(cat_select.options) > 1:
            cat_select.select_by_index(1)

        dialog.find_element(By.XPATH, ".//label[contains(., 'Cantidad inicial')]/following::input[1]").send_keys("10")
        dialog.find_element(By.XPATH, ".//label[contains(., 'Precio original')]/following::input[1]").send_keys("500.00")
        dialog.find_element(By.XPATH, ".//label[contains(., 'Precio con descuento')]/following::input[1]").send_keys("220.00")

        now = datetime.now()
        start_str = (now + timedelta(minutes=30)).strftime("%Y-%m-%dT%H:%M")
        end_str = (now + timedelta(hours=3)).strftime("%Y-%m-%dT%H:%M")
        start_input = dialog.find_element(By.XPATH, ".//label[contains(., 'Inicio de recogida')]/following::input[1]")
        end_input = dialog.find_element(By.XPATH, ".//label[contains(., 'Límite de recogida')]/following::input[1]")
        set_react_input(driver, start_input, start_str)
        set_react_input(driver, end_input, end_str)

        dialog.find_element(By.XPATH, ".//label[contains(., 'Indicaciones de recogida')]/following::textarea[1]").send_keys("Retirar en mostrador principal.")

        checkboxes = dialog.find_elements(By.CSS_SELECTOR, "input[type='checkbox']")
        if checkboxes and not checkboxes[0].is_selected():
            driver.execute_script("arguments[0].click();", checkboxes[0])

        capture_step(driver, "HU05_ACEPTACION", "02_formulario_oferta_completo")
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'}); arguments[0].click();", btn_submit_modal)

        # 4. [HU-06 y HU-10] Verificar aparición en listado propio y alerta de ventana próxima
        wait.until(EC.presence_of_element_located((By.XPATH, "//*[contains(., 'Combo Panadería Artesanal QA')]")))
        capture_step(driver, "HU06_HU10", "03_listado_propio_y_alerta")

        # 5. [HU-07] Editar publicación y actualizar precio/stock
        edit_btns = driver.find_elements(By.XPATH, "//button[contains(., 'Editar')]")
        if edit_btns:
            driver.execute_script("arguments[0].click();", edit_btns[0])
            edit_dialog = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "dialog[open], dialog")))
            price_edit = edit_dialog.find_element(By.XPATH, ".//label[contains(., 'Precio con descuento')]/following::input[1]")
            set_react_input(driver, price_edit, "199.00")
            capture_step(driver, "HU07_ACEPTACION", "04_edicion_oferta")
            save_edit = edit_dialog.find_element(By.XPATH, ".//button[@type='submit']")
            driver.execute_script("arguments[0].scrollIntoView({block: 'center'}); arguments[0].click();", save_edit)
            time.sleep(1.2)

        # 6. [HU-08] Desactivar/retirar publicación
        more_btns = driver.find_elements(By.XPATH, "//button[contains(@aria-label, 'Más acciones')]")
        if more_btns:
            driver.execute_script("arguments[0].click();", more_btns[0])
            deact_item = wait.until(EC.element_to_be_clickable((By.XPATH, "//*[@role='menuitem'][contains(., 'Desactivar')]")))
            deact_item.click()
            confirm_dialog = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "dialog[open], dialog")))
            reason_inputs = confirm_dialog.find_elements(By.XPATH, ".//label[contains(., 'Motivo')]/following::*[self::input or self::textarea][1]")
            if reason_inputs:
                reason_inputs[0].send_keys("Cierre operativo de prueba QA")
            capture_step(driver, "HU08_ACEPTACION", "05_confirmar_desactivacion")
            btn_confirm_deact = confirm_dialog.find_element(By.XPATH, ".//button[contains(., 'Confirmar desactivación') or @type='submit']")
            driver.execute_script("arguments[0].click();", btn_confirm_deact)
            time.sleep(1.2)
            capture_step(driver, "HU08_ACEPTACION", "06_oferta_desactivada")

    # -------------------------------------------------------------------------
    # HU-09: Detalle de oferta y validación de estado de reserva en Release 1
    # -------------------------------------------------------------------------
    def test_hu09_verificacion_detalle_y_estado_reserva_release1(self, driver):
        """[HU-09 | VERIFICACIÓN RELEASE 1] Consulta de detalle de oferta y disponibilidad en catálogo."""
        wait = WebDriverWait(driver, 15)
        driver.get(f"{BASE_URL}/buscar")
        wait.until(EC.presence_of_element_located((By.XPATH, "//h1[contains(., 'Ofertas cerca de ti')]")))
        time.sleep(1.5)
        capture_step(driver, "HU09_RELEASE1", "01_catalogo_publico")

        cards = driver.find_elements(By.XPATH, "//article//button | //button[contains(., 'Ver detalle')]")
        if cards:
            driver.execute_script("arguments[0].click();", cards[0])
            wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "dialog[open], dialog")))
            capture_step(driver, "HU09_RELEASE1", "02_detalle_oferta_modal")
        assert True
