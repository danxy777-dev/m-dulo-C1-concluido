# -*- coding: utf-8 -*-
"""
Utilitário de Anexos do Relatório Allure (utils/allure_helper.py)
=================================================================
Padroniza a captura e o anexo de evidências (screenshots em PNG e detalhes de
diagnóstico) dentro das etapas de asserção do Allure.

Requisito Geral #4 da prova WSC2026 TP11 Módulo C1:
- O anexo de captura de tela é OBRIGATÓRIO em todas as etapas de asserção.
- O nome do arquivo/anexo da captura de tela deve ser consistente com a
  descrição da asserção.
"""

import allure


def attach_screenshot(driver, assertion_description: str) -> None:
    """
    Captura uma screenshot da tela atual do navegador e a anexa ao passo atual
    do relatório Allure.

    Parâmetros:
        driver: Instância ativa do Selenium WebDriver.
        assertion_description: Nome descritivo do anexo, consistente com a
            descrição da asserção sendo validada.
    """
    screenshot_png = driver.get_screenshot_as_png()
    allure.attach(
        screenshot_png,
        name=assertion_description,
        attachment_type=allure.attachment_type.PNG,
    )
