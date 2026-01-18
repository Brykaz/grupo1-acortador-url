import os
import json
import pytest

import main  # importa tu main.py


@pytest.fixture
def client(tmp_path, monkeypatch):
    """
    Crea un cliente de prueba de Flask y redirige urls.json a un archivo temporal
    para no ensuciar tu archivo real.
    """
    main.app.config["TESTING"] = True

    # Crear un urls.json temporal
    test_json = tmp_path / "urls.json"
    test_json.write_text("{}", encoding="utf-8")

    # Cambiar el directorio actual al temporal para que open("urls.json") use ese archivo
    monkeypatch.chdir(tmp_path)

    # Reiniciar el diccionario en memoria
    main.shortened_urls = {}

    with main.app.test_client() as client:
        yield client


def test_generate_short_url_length():
    code = main.generate_short_url()
    assert len(code) == 6


def test_post_crea_url_corta_y_guarda_en_json(client):
    resp = client.post("/", data={"long_url": "https://example.com"})
    assert resp.status_code == 200

    # Verifica que el diccionario tenga 1 elemento
    assert len(main.shortened_urls) == 1

    # Verifica que se guardó en urls.json
    with open("urls.json", "r", encoding="utf-8") as f:
        data = json.load(f)

    assert len(data) == 1


def test_redirect_existente_redirecciona(client):
    # Crear manualmente un short
    main.shortened_urls["abc123"] = "https://example.com"

    resp = client.get("/abc123")
    assert resp.status_code in (301, 302)  # redirección


def test_redirect_inexistente_devuelve_404(client):
    resp = client.get("/noexiste")
    assert resp.status_code == 404