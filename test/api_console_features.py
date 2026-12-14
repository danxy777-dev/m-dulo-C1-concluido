# -*- coding: utf-8 -*-
"""
Suíte de Testes Funcionais - Módulo ApiConsoleFeatures (test/api_console_features.py)
=====================================================================================
Cobre o caso de teste de resposta em streaming e comparação em tela dividida
do Console de API definido no Módulo C1 da prova WSC2026 TP11:
  - test_18_streaming_and_split_screen:
    * Seleção do servidor Gemini-3 Server, preenchimento de System Prompt,
      User Message, Temperatura = 1.0, Top-P = 0.9 e Max Tokens = 1024.
    * Verificação do estado de carregamento ('Enviando...'), estatísticas de
      uso de tokens (Prompt/Completion/Total Tokens).
    * Ativação da Comparação Dividida preservando o painel esquerdo intacto,
      envio independente no painel direito com Claude-4 API Server e atualização
      automática da barra lateral de histórico de requisições.
"""

import allure

from pages.api_console_page import ApiConsolePage
from pages.login_page import LoginPage
from utils.allure_helper import attach_screenshot
from utils.config import ALLURE_EPIC


@allure.epic(ALLURE_EPIC)
@allure.feature("ApiConsoleFeatures")
class TestApiConsoleFeatures:
    """Casos de teste funcionais do módulo Console de API (Teste 18)."""

    # =========================================================================
    # TEST 18 - RESPOSTA EM STREAMING E COMPARAÇÃO EM TELA DIVIDIDA
    # =========================================================================
    @allure.story("API Console - Streaming Response and Split-Screen Comparison")
    @allure.title("test_18_streaming_and_split_screen")
    def test_18_streaming_and_split_screen(self, driver):
        login_page = LoginPage(driver)
        console_page = ApiConsolePage(driver)

        with allure.step("1. Faça login como administrador"):
            login_page.login_as_admin()

        with allure.step("2. Navegue até a página do Console de API"):
            console_page.navigate_via_menu()
            initial_history_count = console_page.get_history_count()

        with allure.step(
            '3-6. Configure a requisição: Servidor Gemini-3 Server, System Prompt, '
            'User Message, Temperatura=1.0, Top-P=0.9, Max Tokens=1024'
        ):
            console_page.configure_request(
                server_name="Gemini-3 Server",
                system_prompt="Você é um assistente prestativo",
                user_message="Por favor, apresente a inteligência artificial em três frases",
                temperature=1.0,
                top_p=0.9,
                max_tokens=1024,
            )

        with allure.step("7. Clique no botão Enviar Requisição"):
            console_page.click_send_request()

        with allure.step('Asserção 1: Após clicar em Enviar, a área de requisição mostra estado de carregamento ("Enviando...")'):
            sending_btn_text = console_page.wait_left_sending_state()
            attach_screenshot(
                driver,
                "Apos clicar em Enviar o botao muda para Enviando",
            )
            assert sending_btn_text == "Enviando..."

        with allure.step("Aguarde a conclusão da resposta em streaming do painel esquerdo"):
            left_response_original = console_page.wait_left_response_complete()
            console_page.wait_history_count(initial_history_count + 1)
            history_after_first = console_page.get_history_count()

        with allure.step(
            "Asserção 2: Após a conclusão, as estatísticas de uso de Token são exibidas "
            "(Prompt Tokens, Completion Tokens, Total Tokens)"
        ):
            token_stats = console_page.get_left_token_usage()
            attach_screenshot(
                driver,
                "Apos a conclusao as estatisticas de uso de Token sao exibidas",
            )
            assert token_stats["visible"] is True
            assert "Prompt Tokens" in token_stats["full_text"]
            assert "Completion Tokens" in token_stats["full_text"]
            assert "Total Tokens" in token_stats["full_text"]
            assert token_stats["prompt_tokens"] > 0
            assert token_stats["completion_tokens"] > 0
            assert (
                token_stats["total_tokens"]
                == token_stats["prompt_tokens"] + token_stats["completion_tokens"]
            )

        with allure.step("8. Clique no botão Comparação Dividida"):
            console_page.enable_split_compare()

        with allure.step("9. No segundo painel, selecione o Servidor de API Claude-4 e clique em Enviar Requisição"):
            console_page.select_right_server("Claude-4 API Server")
            console_page.click_right_send_request()
            right_response = console_page.wait_right_response_complete()
            console_page.wait_history_count(initial_history_count + 2)

        with allure.step("Asserção 3: No modo de comparação dividida, o painel esquerdo preserva sua resposta original inalterada"):
            left_response_after_split = console_page.get_left_response_text()
            attach_screenshot(
                driver,
                "No modo de comparacao dividida o painel esquerdo preserva sua resposta original inalterada",
            )
            assert left_response_after_split == left_response_original
            assert left_response_after_split != ""

        with allure.step("Asserção 4: O painel direito carrega independentemente a resposta do novo modelo"):
            attach_screenshot(
                driver,
                "O painel direito carrega independentemente a resposta do novo modelo",
            )
            assert right_response != ""
            assert right_response != left_response_original

        with allure.step("Asserção 5: A barra lateral de histórico de requisições adiciona automaticamente um novo registro"):
            final_history_count = console_page.get_history_count()
            attach_screenshot(
                driver,
                "A barra lateral de historico de requisicoes adiciona automaticamente um novo registro",
            )
            assert history_after_first == initial_history_count + 1
            assert final_history_count == initial_history_count + 2
