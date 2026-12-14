# -*- coding: utf-8 -*-
"""
Suíte de Testes Funcionais - Módulo ServerFeatures (test/server_features.py)
============================================================================
Cobre os 5 casos de teste de Gerenciamento de Servidor definidos no Módulo C1
da prova WSC2026 TP11:
  - test_07_create_server : Criar servidor e filtrar pela pesquisa
  - test_08_start_server  : Iniciar servidor parado (status, cor e botão)
  - test_09_stop_server   : Parar servidor em execução com confirmação
  - test_10_edit_server   : Editar nome e descrição do servidor LLM-Dev-Test
  - test_11_delete_server : Testar cancelamento e confirmar exclusão de servidor

Arquitetura:
- 100% aderente ao padrão POM (ServerManagementPage + LoginPage).
- Nenhuma espera hardcoded (`time.sleep`) e nenhum `execute_script()`.
"""

import allure

from pages.login_page import LoginPage
from pages.server_management_page import ServerManagementPage
from utils.allure_helper import attach_screenshot
from utils.config import ALLURE_EPIC


@allure.epic(ALLURE_EPIC)
@allure.feature("ServerFeatures")
class TestServerFeatures:
    """Casos de teste funcionais do módulo de Gerenciamento de Servidor (Testes 07 a 11)."""

    def _login_and_open_servers(self, driver) -> ServerManagementPage:
        """Auxiliar interno para autenticar como admin e navegar a Gerenciamento de Servidor."""
        login_page = LoginPage(driver)
        server_page = ServerManagementPage(driver)

        with allure.step("1. Faça login como administrador"):
            login_page.login_as_admin()

        with allure.step("2. Navegue até a página de Gerenciamento de Servidor"):
            server_page.navigate_via_menu()

        return server_page

    # =========================================================================
    # TEST 07 - CRIAR SERVIDOR E VALIDAR PESQUISA
    # =========================================================================
    @allure.story("Server Management - Create Server")
    @allure.title("test_07_create_server")
    def test_07_create_server(self, driver):
        server_page = self._login_and_open_servers(driver)
        server_name = "test-server-01"

        with allure.step("3. Clique no botão Criar Servidor"):
            server_page.open_create_modal()

        with allure.step(
            '4. No formulário: insira nome "test-server-01", tipo "LLM", '
            'Modelo Associado "Test model", Configuração "4xA100 40GB", descrição "Test server"'
        ):
            server_page.fill_server_form(
                name=server_name,
                server_type="LLM",
                model="Test model",
                config="4xA100 40GB",
                description="Test server",
            )

        with allure.step("5. Clique no botão Confirmar"):
            server_page.submit_modal()

        with allure.step('Asserção 1: A mensagem de sucesso "Servidor criado" é exibida'):
            toast_text = server_page.get_toast_message("Servidor criado")
            attach_screenshot(driver, "A mensagem de sucesso Servidor criado e exibida")
            assert "Servidor criado" in toast_text

        with allure.step('Asserção 3: Antes da pesquisa, a nova entrada "test-server-01" aparece na lista de Servidores'):
            server_page.wait_until_server_present(server_name)
            attach_screenshot(
                driver,
                "Antes da pesquisa a nova entrada test-server-01 aparece na lista de Servidores",
            )
            assert server_page.is_server_present(server_name)

        with allure.step("Asserção 2: O status do novo Servidor é Parado"):
            status_text = server_page.get_server_status(server_name)
            attach_screenshot(driver, "O status do novo Servidor e Parado")
            assert status_text == "Parado"

        with allure.step('6. Insira "test-server-01" na caixa de pesquisa'):
            server_page.search_server(server_name)
            server_page.wait_until_server_count(1)

        with allure.step("Asserção 4: Após a pesquisa, apenas um registro aparece na lista de Servidores"):
            count = server_page.get_server_count()
            attach_screenshot(
                driver,
                "Apos a pesquisa apenas um registro na lista de Servidores",
            )
            assert count == 1
            assert server_page.is_server_present(server_name)

    # =========================================================================
    # TEST 08 - INICIAR SERVIDOR
    # =========================================================================
    @allure.story("Server Management - Start Server")
    @allure.title("test_08_start_server")
    def test_08_start_server(self, driver):
        server_page = self._login_and_open_servers(driver)

        with allure.step("2. Localize um Servidor com status Parado na lista e clique no botão Iniciar nessa linha"):
            target_server = server_page.get_first_server_name_by_status("Parado")
            status_before = server_page.get_server_status(target_server)
            color_before = server_page.get_server_status_badge_color(target_server)
            button_before = server_page.get_power_button_text(target_server)
            server_page.click_start_server(target_server)

        with allure.step('Asserção 1: A mensagem de sucesso "Servidor iniciado" é exibida'):
            toast_text = server_page.get_toast_message("Servidor iniciado")
            attach_screenshot(driver, "A mensagem de sucesso Servidor iniciado e exibida")
            assert "Servidor iniciado" in toast_text

        with allure.step("Asserção 2: O status do servidor muda de Parado para Em execução"):
            server_page.wait_until_status_is(target_server, "Em execução")
            status_after = server_page.get_server_status(target_server)
            attach_screenshot(driver, "O status do servidor muda de Parado para Em execucao")
            assert status_before == "Parado"
            assert status_after == "Em execução"

        with allure.step("Asserção 3: A cor do selo de status muda"):
            color_after = server_page.get_server_status_badge_color(target_server)
            attach_screenshot(driver, "A cor do selo de status muda ao iniciar servidor")
            assert color_after != color_before

        with allure.step("Asserção 4: O botão Iniciar muda para o botão Parar"):
            button_after = server_page.get_power_button_text(target_server)
            has_stop_btn = server_page.has_action_button(target_server, "btn-stop")
            has_start_btn = server_page.has_action_button(target_server, "btn-start")
            attach_screenshot(driver, "O botao Iniciar muda para o botao Parar")
            assert button_before == "Iniciar"
            assert button_after == "Parar"
            assert has_stop_btn and not has_start_btn

    # =========================================================================
    # TEST 09 - PARAR SERVIDOR
    # =========================================================================
    @allure.story("Server Management - Stop Server")
    @allure.title("test_09_stop_server")
    def test_09_stop_server(self, driver):
        server_page = self._login_and_open_servers(driver)

        with allure.step("2. Localize um Servidor com status Em execução na lista e clique no botão Parar nessa linha"):
            target_server = server_page.get_first_server_name_by_status("Em execução")
            status_before = server_page.get_server_status(target_server)
            color_before = server_page.get_server_status_badge_color(target_server)
            button_before = server_page.get_power_button_text(target_server)
            server_page.click_stop_server(target_server)

        with allure.step("3. Clique em Confirmar na caixa de diálogo de confirmação"):
            server_page.confirm_dialog()

        with allure.step('Asserção 1: A mensagem de sucesso "Servidor parado" é exibida'):
            toast_text = server_page.get_toast_message("Servidor parado")
            attach_screenshot(driver, "A mensagem de sucesso Servidor parado e exibida")
            assert "Servidor parado" in toast_text

        with allure.step("Asserção 2: O status do servidor muda de Em execução para Parado"):
            server_page.wait_until_status_is(target_server, "Parado")
            status_after = server_page.get_server_status(target_server)
            attach_screenshot(driver, "O status do servidor muda de Em execucao para Parado")
            assert status_before == "Em execução"
            assert status_after == "Parado"

        with allure.step("Asserção 3: A cor do selo de status muda"):
            color_after = server_page.get_server_status_badge_color(target_server)
            attach_screenshot(driver, "A cor do selo de status muda ao parar servidor")
            assert color_after != color_before

        with allure.step("Asserção 4: O botão Parar muda para o botão Iniciar"):
            button_after = server_page.get_power_button_text(target_server)
            has_start_btn = server_page.has_action_button(target_server, "btn-start")
            has_stop_btn = server_page.has_action_button(target_server, "btn-stop")
            attach_screenshot(driver, "O botao Parar muda para o botao Iniciar")
            assert button_before == "Parar"
            assert button_after == "Iniciar"
            assert has_start_btn and not has_stop_btn

    # =========================================================================
    # TEST 10 - EDITAR SERVIDOR
    # =========================================================================
    @allure.story("Server Management - Edit Server")
    @allure.title("test_10_edit_server")
    def test_10_edit_server(self, driver):
        server_page = self._login_and_open_servers(driver)
        original_name = "LLM-Dev-Test"
        updated_name = "updated-server-01"
        updated_description = "Descrição atualizada"

        with allure.step('2. Localize o Servidor alvo "LLM-Dev-Test" na lista e clique no botão Editar'):
            server_page.click_edit_server(original_name)

        with allure.step('3. No formulário, altere o nome para "updated-server-01" e a descrição para "Descrição atualizada"'):
            server_page.fill_server_form(
                name=updated_name,
                description=updated_description,
            )

        with allure.step("4. Clique no botão Salvar"):
            server_page.submit_modal()

        with allure.step('Asserção 1: A mensagem de sucesso "Servidor atualizado" é exibida'):
            toast_text = server_page.get_toast_message("Servidor atualizado")
            attach_screenshot(driver, "A mensagem de sucesso Servidor atualizado e exibida")
            assert "Servidor atualizado" in toast_text

        with allure.step('Asserção 2: O nome do servidor na lista é atualizado para "updated-server-01"'):
            server_page.wait_until_server_present(updated_name)
            attach_screenshot(
                driver,
                "O nome do servidor na lista e atualizado para updated-server-01",
            )
            assert server_page.is_server_present(updated_name)

        with allure.step("Asserção 3: A descrição é atualizada de acordo"):
            actual_description = server_page.get_server_description(updated_name)
            attach_screenshot(driver, "A descricao e atualizada de acordo")
            assert actual_description == updated_description

    # =========================================================================
    # TEST 11 - EXCLUIR SERVIDOR (CANCELAMENTO E CONFIRMAÇÃO)
    # =========================================================================
    @allure.story("Server Management - Delete Server")
    @allure.title("test_11_delete_server")
    def test_11_delete_server(self, driver):
        server_page = self._login_and_open_servers(driver)
        target_server = "Claude-4 API Server"

        with allure.step("2. Registre o número total atual de Servidores na lista"):
            initial_count = server_page.get_server_count()

        with allure.step('3. Clique no botão Excluir do Servidor "Claude-4 API Server"'):
            server_page.click_delete_server(target_server)

        with allure.step("4. Na caixa de diálogo de confirmação, clique em Cancelar"):
            server_page.cancel_dialog()

        with allure.step("Asserção 1: Após clicar em Cancelar, a caixa de diálogo fecha e o Servidor permanece na lista"):
            dialog_closed = server_page.wait_confirm_dialog_closed()
            still_present = server_page.is_server_present(target_server)
            attach_screenshot(
                driver,
                "Apos clicar em Cancelar a caixa de dialogo fecha e o Servidor permanece na lista",
            )
            assert dialog_closed and still_present

        with allure.step("5. Clique em Excluir novamente e depois clique em Confirmar na caixa de diálogo"):
            server_page.click_delete_server(target_server)
            server_page.confirm_dialog()

        with allure.step('Asserção 2: A mensagem de sucesso "Servidor excluído" é exibida'):
            toast_text = server_page.get_toast_message("Servidor excluído")
            attach_screenshot(driver, "A mensagem de sucesso Servidor excluido e exibida")
            assert "Servidor excluído" in toast_text

        with allure.step('Asserção 3: Após a exclusão, o Servidor "Claude-4 API Server" é removido da lista'):
            server_page.wait_until_server_removed(target_server)
            attach_screenshot(
                driver,
                "Apos a exclusao o Servidor Claude-4 API Server e removido da lista",
            )
            assert not server_page.is_server_present(target_server)

        with allure.step("Asserção 4: Após a exclusão, a contagem total de Servidores diminui em 1"):
            server_page.wait_until_server_count(initial_count - 1)
            final_count = server_page.get_server_count()
            attach_screenshot(
                driver,
                "Apos a exclusao a contagem total de Servidores diminui em 1",
            )
            assert final_count == initial_count - 1
