# -*- coding: utf-8 -*-
"""
Suíte de Testes Funcionais - Módulo IntegrationFlows (test/integration_flows.py)
================================================================================
Cobre os 3 fluxos completos de integração ponta a ponta (E2E) definidos no
Módulo C1 da prova WSC2026 TP11:
  - test_19_login_create_server_token_logout:
    Login -> Criar Servidor ("integration-server") -> Iniciar Servidor ->
    Solicitar Token (leitura, 15 dias) -> Copiar Token -> Logout.
  - test_20_token_expiry_warning_and_renewal:
    Login -> Localizar token com selo amarelo "Expiring Soon" -> Renovar para
    45 dias -> Validar atualização de validade e status Ativo.
  - test_21_api_console_complete_workflow:
    Login -> Requisição A (GPT-5 Production, Java Hello World) -> Salvar como
    Predefinição ("Java Code Generation", etiqueta "coding") -> Comparação
    Dividida com Claude-4 API Server -> Favoritar registro -> Excluir registro
    -> Pesquisar "quicksort" e restaurar parâmetros -> Selecionar predefinição
    "Java Code Generation" e validar preenchimento automático completo.
"""

import re

import allure

from pages.api_console_page import ApiConsolePage
from pages.dashboard_page import DashboardPage
from pages.login_page import LoginPage
from pages.server_management_page import ServerManagementPage
from pages.token_management_page import TokenManagementPage
from utils.allure_helper import attach_screenshot
from utils.clipboard_helper import clear_clipboard, get_clipboard_text
from utils.config import ALLURE_EPIC

TOKEN_PATTERN = re.compile(r"^sk-[a-zA-Z0-9]+$")


@allure.epic(ALLURE_EPIC)
@allure.feature("IntegrationFlows")
class TestIntegrationFlows:
    """Casos de teste de integração ponta a ponta (Testes 19 a 21)."""

    # =========================================================================
    # TEST 19 - FLUXO COMPLETO: LOGIN -> CRIAR SERVIDOR -> TOKEN -> LOGOUT
    # =========================================================================
    @allure.story("Apply Token Flows - Login, Create Server, Apply Token, Logout")
    @allure.title("test_19_login_create_server_token_logout")
    def test_19_login_create_server_token_logout(self, driver):
        login_page = LoginPage(driver)
        dashboard_page = DashboardPage(driver)
        server_page = ServerManagementPage(driver)
        token_page = TokenManagementPage(driver)
        server_name = "integration-server"

        with allure.step("1. Faça login como administrador"):
            login_page.login_as_admin()

        with allure.step('2. Navegue até Gerenciamento de Servidor e crie o servidor LLM "integration-server"'):
            server_page.navigate_via_menu()
            server_page.create_server(
                name=server_name,
                server_type="LLM",
                model="Test model",
                config="2xA100 40GB",
                description="Servidor de teste de integração",
            )
            server_page.get_toast_message("Servidor criado")
            server_page.wait_until_server_present(server_name)
            status_before = server_page.get_server_status(server_name)

        with allure.step("3. Inicie o servidor criado"):
            server_page.click_start_server(server_name)
            server_page.get_toast_message("Servidor iniciado")
            server_page.wait_until_status_is(server_name, "Em execução")

        with allure.step("Asserção 1: O status do servidor muda de Parado para Em Execução"):
            status_after = server_page.get_server_status(server_name)
            attach_screenshot(
                driver,
                "O status do servidor muda de Parado para Em Execucao",
            )
            assert status_before == "Parado"
            assert status_after == "Em execução"

        with allure.step(
            '4. Navegue até Gerenciamento de Token e solicite um Token (Leitura, 15 dias) '
            'para "integration-server"'
        ):
            token_page.navigate_via_menu()
            initial_token_count = token_page.get_token_count()
            token_page.apply_token(
                server_name=server_name,
                scope="Leitura",
                validity_days=15,
            )
            token_page.get_toast_message("Token solicitado com sucesso")
            token_page.wait_for_token_count(initial_token_count + 1)

        with allure.step("Asserção 2: O Token é aplicado com status Ativo e Expira em 15 dias"):
            new_token = token_page.get_first_token_info()
            attach_screenshot(
                driver,
                "O Token e aplicado com status Ativo e Expira em 15 dias",
            )
            assert new_token["server"] == server_name
            assert new_token["status"] == "Ativo"
            assert new_token["validity"] == "15 dias"
            assert "Expira em 15 dias" in new_token["expires"]

        with allure.step("5. Clique no botão Copiar para copiar o Token"):
            clear_clipboard()
            token_page.click_copy_by_token_id(new_token["id"])
            token_page.get_toast_message("Copiado para a área de transferência")
            copied = get_clipboard_text()
            assert TOKEN_PATTERN.match(copied), f"Token copiado inválido: '{copied}'"

        with allure.step("6. Clique em Logout no menu do usuário no canto superior direito"):
            dashboard_page.logout()
            login_page.wait_until_loaded()
            assert login_page.is_on_login_page()

    # =========================================================================
    # TEST 20 - AVISO DE EXPIRAÇÃO E RENOVAÇÃO DE TOKEN
    # =========================================================================
    @allure.story("Token Expiry Warning and Renewal Integration")
    @allure.title("test_20_token_expiry_warning_and_renewal")
    def test_20_token_expiry_warning_and_renewal(self, driver):
        login_page = LoginPage(driver)
        token_page = TokenManagementPage(driver)

        with allure.step("1. Faça login como administrador"):
            login_page.login_as_admin()

        with allure.step("2. Navegue até a página de Gerenciamento de Token"):
            token_page.navigate_via_menu()

        with allure.step('3. Selecione o token expirando marcado com selo amarelo "Expiring Soon"'):
            expiring_token_id = token_page.get_expiring_soon_token_id()
            info_before = token_page.get_token_info_by_id(expiring_token_id)
            assert info_before["expiring_soon"] is True

        with allure.step("3-4. Clique em Renovar Token e defina o Período de Validade para 45 dias"):
            token_page.renew_token(expiring_token_id, new_validity_days=45)
            token_page.get_toast_message("Token renovado com sucesso")
            token_page.wait_until_token_validity_is(expiring_token_id, "45 dias")

        with allure.step("Asserção 1: Após a renovação, o período de validade do Token é atualizado e o status é Ativo"):
            info_after = token_page.get_token_info_by_id(expiring_token_id)
            attach_screenshot(
                driver,
                "Apos a renovacao o periodo de validade do Token e atualizado e o status e Ativo",
            )
            assert info_after["validity"] == "45 dias"
            assert info_after["validity"] != info_before["validity"]
            assert "Expira em 45 dias" in info_after["expires"]
            assert info_after["status"] == "Ativo"
            assert info_after["expiring_soon"] is False

    # =========================================================================
    # TEST 21 - FLUXO COMPLETO DO CONSOLE DE API
    # =========================================================================
    @allure.story("API Console Complete Workflow - Request, Save Preset, Compare, History")
    @allure.title("test_21_api_console_complete_workflow")
    def test_21_api_console_complete_workflow(self, driver):
        login_page = LoginPage(driver)
        console_page = ApiConsolePage(driver)

        with allure.step("1. Faça login como administrador"):
            login_page.login_as_admin()

        with allure.step("2. Navegue até o Console de API"):
            console_page.navigate_via_menu()
            initial_history_count = console_page.get_history_count()

        with allure.step(
            '3. Construa a Solicitação A: GPT-5 Production, System Prompt="You are a coding teacher", '
            'User Message="Write a Hello World in Java", Temperatura=0.3, Top-P=0.7, Max Tokens=1024'
        ):
            console_page.configure_request(
                server_name="GPT-5 Production",
                system_prompt="You are a coding teacher",
                user_message="Write a Hello World in Java",
                temperature=0.3,
                top_p=0.7,
                max_tokens=1024,
            )

        with allure.step("4. Clique em Enviar Solicitação e aguarde a conclusão da resposta em streaming"):
            console_page.click_send_request()
            console_page.wait_left_response_complete()
            console_page.wait_history_count(initial_history_count + 1)

        with allure.step('5. Clique em Salvar como Predefinição, nomeie "Java Code Generation" e adicione etiqueta "coding"'):
            console_page.save_as_preset(name="Java Code Generation", tag="coding")

        with allure.step("6. Mude para o modo de Comparação Dividida e selecione Claude-4 API Server no lado direito"):
            console_page.enable_split_compare()
            console_page.select_right_server("Claude-4 API Server")

        with allure.step("7. Clique em Enviar Solicitação no lado direito e aguarde a conclusão da resposta"):
            console_page.click_right_send_request()
            console_page.wait_right_response_complete()
            console_page.wait_history_count(initial_history_count + 2)

        # Identifica o registro recém-criado no topo da barra lateral de histórico
        history_ids_after_requests = console_page.get_history_ids()
        newest_history_id = history_ids_after_requests[0]

        with allure.step("8. Clique no botão Favorito (estrela) do registro recém-criado na barra lateral de histórico"):
            console_page.click_favorite_history_item(newest_history_id)

        with allure.step("Asserção 1: Após favoritar, o ícone de estrela aparece na entrada do histórico"):
            is_favorited = console_page.is_history_item_favorited(newest_history_id)
            attach_screenshot(
                driver,
                "Apos favoritar o icone de estrela aparece na entrada do historico",
            )
            assert is_favorited is True

        with allure.step("9. Exclua o registro recém-criado na barra lateral de histórico de solicitações"):
            count_before_delete = console_page.get_history_count()
            console_page.delete_history_item(newest_history_id)

        with allure.step("Asserção 2: Após excluir o registro, ele desaparece na barra lateral de histórico"):
            ids_after_delete = console_page.get_history_ids()
            count_after_delete = console_page.get_history_count()
            attach_screenshot(
                driver,
                "Apos excluir o registro ele desaparece na barra lateral de historico",
            )
            assert newest_history_id not in ids_after_delete
            assert count_after_delete == count_before_delete - 1

        with allure.step('10. Digite "quicksort" na caixa de pesquisa da barra lateral de histórico'):
            console_page.search_history("quicksort")
            console_page.wait_history_count(1)

        with allure.step("Asserção 3: A pesquisa no histórico filtra corretamente para mostrar apenas registros correspondentes"):
            filtered_messages = console_page.get_history_messages()
            attach_screenshot(
                driver,
                "A pesquisa no historico filtra corretamente para mostrar apenas registros correspondentes",
            )
            assert len(filtered_messages) >= 1
            assert all("quicksort" in msg.lower() for msg in filtered_messages)

        with allure.step("11. Clique no registro pesquisado para restaurar os parâmetros"):
            params_before_restore = console_page.get_current_parameters()
            console_page.click_first_history_item_to_restore()
            params_after_restore = console_page.get_current_parameters()

        with allure.step(
            "Asserção 4: Clicar em um registro do histórico restaura todos os parâmetros "
            "(Servidor, Nome do Modelo, Prompt do Sistema, Mensagem do Usuário)"
        ):
            attach_screenshot(
                driver,
                "Clicar em um registro do historico restaura todos os parametros",
            )
            assert params_after_restore["server"] == "GPT-5 Production"
            assert params_after_restore["model"] == "GPT-5"
            assert params_after_restore["system_prompt"] != params_before_restore["system_prompt"]
            assert params_after_restore["user_message"] != params_before_restore["user_message"]
            assert "quicksort" in params_after_restore["user_message"].lower()

        with allure.step('Asserção 5: "Java Code Generation" aparece no menu suspenso de predefinições'):
            preset_options = console_page.get_preset_options()
            attach_screenshot(
                driver,
                "Java Code Generation aparece no menu suspenso de predefinicoes",
            )
            assert "Java Code Generation" in preset_options

        with allure.step('12. No menu suspenso de predefinições, selecione "Java Code Generation"'):
            console_page.select_preset("Java Code Generation")
            restored_from_preset = console_page.get_current_parameters()

        with allure.step(
            'Asserção 6: Ao selecionar a predefinição "Java Code Generation", o sistema preenche '
            "automaticamente os parâmetros correspondentes às configurações salvas"
        ):
            attach_screenshot(
                driver,
                "Ao selecionar a predefinicao Java Code Generation o sistema preenche automaticamente os parametros",
            )
            assert restored_from_preset["server"] == "GPT-5 Production"
            assert restored_from_preset["model"] == "GPT-5"
            assert restored_from_preset["system_prompt"] == "You are a coding teacher"
            assert restored_from_preset["user_message"] == "Write a Hello World in Java"
            assert restored_from_preset["temperature"] == "0.3"
            assert restored_from_preset["top_p"] == "0.7"
            assert restored_from_preset["max_tokens"] == "1024"
