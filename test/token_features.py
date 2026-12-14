# -*- coding: utf-8 -*-
"""
Suíte de Testes Funcionais - Módulo TokenFeatures (test/token_features.py)
==========================================================================
Cobre os 3 casos de teste de Gerenciamento de Token definidos no Módulo C1
da prova WSC2026 TP11:
  - test_12_apply_token : Solicitar novo token de API (servidor, escopo, validade)
  - test_13_copy_token  : Copiar token para a área de transferência e validar regex `sk-`
  - test_14_revoke_token: Revogar token ativo com confirmação e validar mudança de cor

Arquitetura:
- 100% POM (`TokenManagementPage` + `LoginPage`).
- Leitura da área de transferência via `utils/clipboard_helper.py` (`tkinter`),
  sem JavaScript (`execute_script()`).
"""

import re

import allure

from pages.login_page import LoginPage
from pages.token_management_page import TokenManagementPage
from utils.allure_helper import attach_screenshot
from utils.clipboard_helper import clear_clipboard, get_clipboard_text
from utils.config import ALLURE_EPIC

# Padrão oficial do formato de Token exigido pela prova e pela rubrica: "sk-xx"
TOKEN_PATTERN = re.compile(r"^sk-[a-zA-Z0-9]+$")


@allure.epic(ALLURE_EPIC)
@allure.feature("TokenFeatures")
class TestTokenFeatures:
    """Casos de teste funcionais do módulo de Gerenciamento de Token (Testes 12 a 14)."""

    def _login_and_open_tokens(self, driver) -> TokenManagementPage:
        """Auxiliar interno para autenticar como admin e abrir Gerenciamento de Token."""
        login_page = LoginPage(driver)
        token_page = TokenManagementPage(driver)

        with allure.step("1. Faça login como administrador"):
            login_page.login_as_admin()

        with allure.step("2. Navegue até a página de Gerenciamento de Token"):
            token_page.navigate_via_menu()

        return token_page

    # =========================================================================
    # TEST 12 - SOLICITAR NOVO TOKEN
    # =========================================================================
    @allure.story("Token Management - Apply for New Token")
    @allure.title("test_12_apply_token")
    def test_12_apply_token(self, driver):
        token_page = self._login_and_open_tokens(driver)
        initial_count = token_page.get_token_count()

        with allure.step("3. Clique no botão Solicitar Token"):
            token_page.open_apply_token_modal()

        with allure.step('4. Selecione o Servidor associado "GPT-5 Production"'):
            token_page.select_associated_server("GPT-5 Production")

        with allure.step("5. Selecione o escopo de permissão de leitura"):
            token_page.select_permission_scope("Leitura")

        with allure.step("6. Defina o período de validade para 60 dias"):
            token_page.select_validity_period(60)

        with allure.step("7. Clique no botão OK"):
            token_page.submit_apply_token()

        with allure.step('Asserção 1: A mensagem de sucesso "Token solicitado com sucesso" é exibida'):
            toast_text = token_page.get_toast_message("Token solicitado com sucesso")
            attach_screenshot(
                driver,
                "A mensagem de sucesso Token solicitado com sucesso e exibida",
            )
            assert "Token solicitado com sucesso" in toast_text

        with allure.step("Asserção 2: Um novo registro aparece na lista de Tokens"):
            token_page.wait_for_token_count(initial_count + 1)
            new_token = token_page.get_first_token_info()
            attach_screenshot(driver, "Um novo registro aparece na lista de Tokens")
            assert token_page.get_token_count() == initial_count + 1

        with allure.step("Asserção 3: O status do novo Token é Ativo"):
            attach_screenshot(driver, "O status do novo Token e Ativo")
            assert new_token["status"] == "Ativo"

        with allure.step('Asserção 4: O Servidor associado está correto ("GPT-5 Production")'):
            attach_screenshot(driver, "O Servidor associado do novo Token esta correto")
            assert new_token["server"] == "GPT-5 Production"

        with allure.step("Asserção 5: O Período de validade está correto (60 dias)"):
            attach_screenshot(driver, "O Periodo de validade do novo Token esta correto")
            assert new_token["validity"] == "60 dias"
            assert "Expira em 60 dias" in new_token["expires"]

    # =========================================================================
    # TEST 13 - COPIAR TOKEN PARA A ÁREA DE TRANSFERÊNCIA
    # =========================================================================
    @allure.story("Token Management - Copy Token")
    @allure.title("test_13_copy_token")
    def test_13_copy_token(self, driver):
        token_page = self._login_and_open_tokens(driver)

        # Limpa o clipboard antes de clicar em Copiar para provar que o valor
        # lido veio realmente do clique no botão Copiar da aplicação.
        clear_clipboard()

        with allure.step('2-3. Localize o Token cujo servidor associado é "Gemini-3 Server" e clique no botão Copiar'):
            token_page.click_copy_by_server_name("Gemini-3 Server")

        with allure.step('Asserção 1: A mensagem "Copiado para a área de transferência" é exibida'):
            toast_text = token_page.get_toast_message("Copiado para a área de transferência")
            attach_screenshot(
                driver,
                "A mensagem Copiado para a area de transferencia e exibida",
            )
            assert "Copiado para a área de transferência" in toast_text

        with allure.step('Asserção 2: O conteúdo da área de transferência corresponde ao padrão de Token "sk-xx"'):
            clipboard_value = get_clipboard_text()
            attach_screenshot(
                driver,
                "O formato do conteudo da area de transferencia corresponde ao padrao sk-xx",
            )
            assert TOKEN_PATTERN.match(clipboard_value), (
                f"Conteúdo do clipboard '{clipboard_value}' não corresponde ao padrão '^sk-[a-zA-Z0-9]+$'."
            )

    # =========================================================================
    # TEST 14 - REVOGAR TOKEN
    # =========================================================================
    @allure.story("Token Management - Revoke Token")
    @allure.title("test_14_revoke_token")
    def test_14_revoke_token(self, driver):
        token_page = self._login_and_open_tokens(driver)

        with allure.step('2-3. Localize o Token cujo servidor associado é "Claude-4 API Server" e clique em Revogar'):
            target_token_id = token_page.get_token_id_by_server(
                "Claude-4 API Server", status_attr="active"
            )
            status_before = token_page.get_token_info_by_id(target_token_id)["status"]
            color_before = token_page.get_token_status_badge_color(target_token_id)
            token_page.click_revoke_by_token_id(target_token_id)

        with allure.step("4. Clique em Confirmar na caixa de diálogo de confirmação"):
            token_page.confirm_dialog()

        with allure.step('Asserção 1: A mensagem de sucesso "Token revogado" é exibida'):
            toast_text = token_page.get_toast_message("Token revogado")
            attach_screenshot(driver, "A mensagem de sucesso Token revogado e exibida")
            assert "Token revogado" in toast_text

        with allure.step("Asserção 2: O status do Token muda de Ativo para Revogado"):
            token_page.wait_until_token_status_is(target_token_id, "Revogado")
            status_after = token_page.get_token_info_by_id(target_token_id)["status"]
            attach_screenshot(driver, "O status do Token muda de Ativo para Revogado")
            assert status_before == "Ativo"
            assert status_after == "Revogado"

        with allure.step("Asserção 3: A cor do selo de status muda"):
            color_after = token_page.get_token_status_badge_color(target_token_id)
            attach_screenshot(driver, "A cor do selo de status do Token muda")
            assert color_after != color_before
