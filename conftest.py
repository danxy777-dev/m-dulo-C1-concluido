# -*- coding: utf-8 -*-
"""
Configuração de Fixtures e Hooks do Pytest (conftest.py)
========================================================
Define o ciclo de vida do navegador (WebDriver), o isolamento de dados entre
casos de teste e a captura automática de evidências em caso de falha inesperada.

Conformidade com a prova WSC2026 TP11 Módulo C1:
- Requisito Geral #2: configura espera implícita global de 10 segundos
  (`driver.implicitly_wait(10)`).
- Requisito Geral #3: não utiliza `execute_script()`.
- Requisito Geral #6: garante isolamento/estabilidade entre execuções e
  rastreabilidade de exceções (captura de tela e URL anexadas no Allure caso
  ocorra qualquer erro inesperado fora de uma etapa de asserção).
"""

import os
import allure
import pytest
from selenium import webdriver

from utils.config import IMPLICIT_WAIT_SECONDS
from utils.simulator_helper import reset_simulator_data


@pytest.fixture(autouse=True)
def reset_simulator_state():
    """
    Fixture automática executada ANTES de cada teste.

    Restaura o banco em memória do simulador para o estado inicial antes de
    cada caso de teste, garantindo independência total entre os 21 casos
    (por exemplo, evita que a exclusão de 'Claude-4 API Server' no test_11
    quebre os testes 14, 18 e 21).
    """
    reset_simulator_data()
    yield


@pytest.fixture
def driver(request):
    """
    Inicializa uma instância limpa do Google Chrome para cada caso de teste.

    Configurações aplicadas:
    - `--start-maximized`: garante janela maximizada para evitar colapso de
      layout responsivo (ex.: grade de 3 colunas do Console de API).
    - Permissões de clipboard habilitadas para `localhost` e `127.0.0.1` para
      que o botão 'Copiar' do gerenciamento de tokens funcione sem pop-ups.
    - Suporte opcional ao modo headless via variável de ambiente
      `AMP_HEADLESS=1` (por padrão abre o navegador visível, como na prova).
    - Espera implícita global definida exatamente em 10 segundos.
    """
    options = webdriver.ChromeOptions()
    options.add_argument("--start-maximized")
    options.add_argument("--window-size=1920,1080")

    if os.environ.get("AMP_HEADLESS") == "1":
        options.add_argument("--headless=new")

    # Permite acesso à área de transferência sem bloqueios de permissão no Chrome
    options.add_experimental_option(
        "prefs",
        {
            "profile.content_settings.exceptions.clipboard": {
                "http://localhost:8300,*": {"setting": 1},
                "http://127.0.0.1:8300,*": {"setting": 1},
            }
        },
    )

    browser = webdriver.Chrome(options=options)
    # Requisito Geral #2: Espera implícita global de 10 segundos
    browser.implicitly_wait(IMPLICIT_WAIT_SECONDS)

    yield browser

    # Se o teste falhar por exceção inesperada, anexa screenshot de diagnóstico
    rep_call = getattr(request.node, "rep_call", None)
    if rep_call is not None and rep_call.failed:
        try:
            allure.attach(
                browser.get_screenshot_as_png(),
                name="Diagnostico de falha - estado final da tela",
                attachment_type=allure.attachment_type.PNG,
            )
            allure.attach(
                browser.current_url,
                name="URL no momento da falha",
                attachment_type=allure.attachment_type.TEXT,
            )
        except Exception:
            # Evita mascarar o erro original caso o navegador já tenha fechado
            pass

    browser.quit()


@pytest.hookimpl(hookwrapper=True, tryfirst=True)
def pytest_runtest_makereport(item, call):
    """
    Hook do Pytest que disponibiliza o resultado de cada fase (`setup`, `call`,
    `teardown`) no objeto `item`, permitindo à fixture `driver` detectar falhas
    e anexar evidências de rastreabilidade ao relatório Allure.
    """
    outcome = yield
    rep = outcome.get_result()
    setattr(item, f"rep_{rep.when}", rep)
