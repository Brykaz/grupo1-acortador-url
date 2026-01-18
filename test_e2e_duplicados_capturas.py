import os
import re
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

APP_URL = "http://localhost:5000/"
URL_LARGA = "https://example.org/articulo/123"

EVID_DIR = "evidencias"  # carpeta donde se guardan capturas

def ensure_dir(path: str):
    if not os.path.exists(path):
        os.makedirs(path)

def take_screenshot(driver, filename: str):
    """Guarda una captura PNG en la carpeta de evidencias."""
    ensure_dir(EVID_DIR)
    path = os.path.join(EVID_DIR, filename)
    driver.save_screenshot(path)
    print(f"Captura guardada: {path}")

def get_driver():
    service = Service(ChromeDriverManager().install())
    options = webdriver.ChromeOptions()
    # options.add_argument("--headless=new")  # si quieres sin interfaz, descomenta
    return webdriver.Chrome(service=service, options=options)

def extraer_short_url(texto: str) -> str:
    # Extrae el short URL de un texto tipo: "Shortened URL: http://localhost:5000/Ab12Xy"
    m = re.search(r"(http://localhost:5000/\w+)", texto)
    assert m, f"No encontré el short URL en: {texto}"
    return m.group(1)

def test_deteccion_duplicados_con_capturas():
    driver = get_driver()
    wait = WebDriverWait(driver, 10)

    try:
        # =============================
        # CAPTURA 1: Formulario (antes)
        # =============================
        print("APP_URL =", repr(APP_URL))
        driver.get(APP_URL)
        wait.until(EC.presence_of_element_located((By.NAME, "long_url")))
        take_screenshot(driver, "01_formulario_antes.png")

        # Primer acortado
        campo = driver.find_element(By.NAME, "long_url")
        campo.clear()
        campo.send_keys(URL_LARGA)

        # Clic en Acortar
        driver.find_element(By.CSS_SELECTOR, "button[type='submit'], input[type='submit']").click()

        # Esperar respuesta
        body1 = wait.until(EC.presence_of_element_located((By.TAG_NAME, "body"))).text
        short1 = extraer_short_url(body1)

        # =============================
        # CAPTURA 2: Resultado 1
        # =============================
        take_screenshot(driver, "02_resultado_primer_acortado.png")
        print("Short URL #1:", short1)

        # =============================
        # CAPTURA 3: Segundo intento (misma URL)
        # =============================
        driver.get(APP_URL)
        wait.until(EC.presence_of_element_located((By.NAME, "long_url")))
        campo = driver.find_element(By.NAME, "long_url")
        campo.clear()
        campo.send_keys(URL_LARGA)

        take_screenshot(driver, "03_formulario_segundo_intento.png")

        driver.find_element(By.CSS_SELECTOR, "button[type='submit'], input[type='submit']").click()
        body2 = wait.until(EC.presence_of_element_located((By.TAG_NAME, "body"))).text
        short2 = extraer_short_url(body2)

        # =============================
        # CAPTURA 4: Resultado 2 (debe ser igual)
        # =============================
        take_screenshot(driver, "04_resultado_segundo_acortado.png")
        print("Short URL #2:", short2)

        # Validación clave (duplicados)
        assert short1 == short2, f"❌ No reutilizó código: {short1} != {short2}"
        print("✅ Detección de duplicados OK (mismo short URL).")

        # =============================
        # CAPTURA 5 (opcional): Redirección
        # =============================
        driver.get(short1)
        time.sleep(2)
        take_screenshot(driver, "05_redireccion.png")
        print("URL final tras redirección:", driver.current_url)

    finally:
        driver.quit()

if __name__ == "__main__":
    test_deteccion_duplicados_con_capturas()