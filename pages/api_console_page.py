# -*- coding: utf-8 -*-
"""
Page Object do Console de API (pages/api_console_page.py)
=========================================================
Encapsula todos os seletores (locators) e interações da tela `/console`:
- Construtor de requisições (painel esquerdo): predefinições, seleção de
  servidor, nome do modelo, System Prompt, User Message, controles de
  Temperatura, Top-P e Max Tokens (sem uso de JavaScript!).
- Envio de requisição com monitoramento do estado de carregamento ('Enviando...'),
  conclusão do streaming e leitura das estatísticas de uso de tokens
  (Prompt Tokens, Completion Tokens, Total Tokens).
- Modo de Comparação em Tela Dividida (painel direito independente).
- Salvar e aplicar predefinições (Presets).
- Barra lateral de Histórico de Requisições: contagem, favoritar (estrela),
  excluir registro, pesquisar e clicar em registro para restaurar parâmetros.

Casos de teste atendidos:
- `test_18_streaming_and_split_screen`
- `test_21_api_console_complete_workflow`
"""

from contextlib import suppress
from typing import Dict, List, Optional

from selenium.common.exceptions import StaleElementReferenceException
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support.ui import WebDriverWait

from pages.base_page import BasePage
from utils.config import CONSOLE_STREAMING_TIMEOUT, CONSOLE_URL


class ApiConsolePage(BasePage):
    """Page Object da página do Console de API (`/console`)."""

    # =========================================================================
    # URL E LOCATORS (SELETORES DO CONSOLE DE API)
    # =========================================================================
    URL = CONSOLE_URL

    # Construtor de requisições (painel esquerdo)
    REQUEST_BUILDER = (By.ID, "request-builder")
    PRESET_SELECT = (By.ID, "preset-select")
    SERVER_SELECT = (By.ID, "console-server")
    MODEL_INPUT = (By.ID, "console-model")
    SYSTEM_PROMPT_INPUT = (By.ID, "system-prompt")
    USER_MESSAGE_INPUT = (By.ID, "user-message")

    # Controles deslizantes (sliders) e seus campos numéricos sincronizados
    # Obs.: o simulador mantém um input de texto sincronizado ao range; digitar
    # o valor e pressionar TAB dispara o evento `change` nativamente sem JS.
    TEMPERATURE_INPUT = (By.ID, "temperature-input")
    TEMPERATURE_VALUE = (By.ID, "temperature-value")
    TOP_P_INPUT = (By.ID, "top-p-input")
    TOP_P_VALUE = (By.ID, "top-p-value")
    MAX_TOKENS_INPUT = (By.ID, "max-tokens")

    # Botões principais do construtor
    SEND_REQUEST_BTN = (By.ID, "send-request-btn")
    SAVE_PRESET_BTN = (By.ID, "save-preset-btn")
    SPLIT_COMPARE_BTN = (By.ID, "split-compare-btn")

    # Painel de resposta esquerdo (principal)
    LEFT_RESPONSE_PANEL = (By.ID, "response-panel-left")
    LEFT_RESPONSE_CONTENT = (By.ID, "left-response-content")
    LEFT_TOKEN_USAGE = (By.ID, "left-token-usage")
    LEFT_PROMPT_TOKENS = (By.ID, "left-prompt-tokens")
    LEFT_COMPLETION_TOKENS = (By.ID, "left-completion-tokens")
    LEFT_TOTAL_TOKENS = (By.ID, "left-total-tokens")

    # Painel de resposta direito (modo Comparação Dividida)
    RIGHT_RESPONSE_PANEL = (By.ID, "response-panel-right")
    RIGHT_SERVER_SELECT = (By.ID, "right-server-select")
    RIGHT_SEND_BTN = (By.ID, "right-send-btn")
    RIGHT_RESPONSE_CONTENT = (By.ID, "right-response-content")
    RIGHT_TOKEN_USAGE = (By.ID, "right-token-usage")
    RIGHT_PROMPT_TOKENS = (By.ID, "right-prompt-tokens")
    RIGHT_COMPLETION_TOKENS = (By.ID, "right-completion-tokens")
    RIGHT_TOTAL_TOKENS = (By.ID, "right-total-tokens")

    # Modal 'Salvar como Predefinição' (#preset-modal)
    PRESET_MODAL = (By.ID, "preset-modal")
    PRESET_FORM_ERROR = (By.ID, "preset-form-error")
    PRESET_NAME_INPUT = (By.ID, "preset-name")
    PRESET_TAG_INPUT = (By.ID, "preset-tag")
    PRESET_MODAL_SAVE_BTN = (By.ID, "preset-modal-save")
    PRESET_MODAL_CANCEL_BTN = (By.ID, "preset-modal-cancel")

    # Barra lateral de histórico de requisições
    HISTORY_SIDEBAR = (By.ID, "history-sidebar")
    HISTORY_SEARCH_INPUT = (By.ID, "history-search")
    HISTORY_LIST = (By.ID, "history-list")
    HISTORY_ITEMS = (By.CSS_SELECTOR, "#history-list .history-item")
    HISTORY_ITEM_MESSAGE = (By.CSS_SELECTOR, ".history-message")
    HISTORY_ITEM_FAV_ICON = (By.CSS_SELECTOR, ".favorite-icon")
    HISTORY_ITEM_FAV_BTN = (By.CSS_SELECTOR, ".btn-favorite")
    HISTORY_ITEM_DELETE_BTN = (By.CSS_SELECTOR, ".btn-delete-history")

    # =========================================================================
    # NAVEGAÇÃO
    # =========================================================================
    def navigate_via_menu(self) -> None:
        """Clica em 'API Console' na sidebar e aguarda o construtor e histórico."""
        self.click(self.NAV_CONSOLE)
        self.wait_url_contains("/console")
        self.wait_visible(self.REQUEST_BUILDER)
        self.wait_visible(self.HISTORY_SIDEBAR)
        self.wait_present(self.HISTORY_ITEMS)

    # =========================================================================
    # CONSTRUTOR DE REQUISIÇÕES (PAINEL ESQUERDO)
    # =========================================================================
    def select_server(self, server_name: str) -> None:
        """Seleciona o servidor no dropdown do painel esquerdo."""
        self.select_by_partial_text(self.SERVER_SELECT, server_name)

    def enter_system_prompt(self, prompt: str) -> None:
        """Preenche o campo 'System Prompt'."""
        self.type_text(self.SYSTEM_PROMPT_INPUT, prompt)

    def enter_user_message(self, message: str) -> None:
        """Preenche o campo 'User Message'."""
        self.type_text(self.USER_MESSAGE_INPUT, message)

    def set_temperature(self, value: float) -> None:
        """
        Ajusta o controle de Temperatura usando o campo sincronizado + TAB
        (dispara o evento `change` nativamente, sem JavaScript) e aguarda o
        rótulo do slider refletir o novo valor.
        """
        expected_display = str(float(f"{value:.2f}")).rstrip("0").rstrip(".") or "0"
        self.type_text(self.TEMPERATURE_INPUT, str(value), press_tab=True)
        self.wait.until(lambda d: self.get_text(self.TEMPERATURE_VALUE) == expected_display)

    def set_top_p(self, value: float) -> None:
        """
        Ajusta o controle de Top-P usando o campo sincronizado + TAB e aguarda
        o rótulo do slider refletir o novo valor.
        """
        expected_display = str(float(f"{value:.2f}")).rstrip("0").rstrip(".") or "0"
        self.type_text(self.TOP_P_INPUT, str(value), press_tab=True)
        self.wait.until(lambda d: self.get_text(self.TOP_P_VALUE) == expected_display)

    def set_max_tokens(self, max_tokens: int) -> None:
        """Define o valor do campo 'Max Tokens'."""
        self.type_text(self.MAX_TOKENS_INPUT, str(max_tokens))

    def configure_request(
        self,
        server_name: str,
        system_prompt: str,
        user_message: str,
        temperature: float,
        top_p: float,
        max_tokens: int,
    ) -> None:
        """Preenche todos os parâmetros de uma requisição no construtor."""
        self.select_server(server_name)
        self.enter_system_prompt(system_prompt)
        self.enter_user_message(user_message)
        self.set_temperature(temperature)
        self.set_top_p(top_p)
        self.set_max_tokens(max_tokens)

    def get_current_parameters(self) -> Dict[str, str]:
        """
        Lê e retorna todos os parâmetros atualmente preenchidos no construtor
        de requisições (útil para validar restauração de histórico e predefinições).
        """
        return {
            "server": self.get_selected_text(self.SERVER_SELECT),
            "model": self.get_value(self.MODEL_INPUT),
            "system_prompt": self.get_value(self.SYSTEM_PROMPT_INPUT),
            "user_message": self.get_value(self.USER_MESSAGE_INPUT),
            "temperature": self.get_text(self.TEMPERATURE_VALUE),
            "top_p": self.get_text(self.TOP_P_VALUE),
            "max_tokens": self.get_value(self.MAX_TOKENS_INPUT),
        }

    # =========================================================================
    # ENVIO DE REQUISIÇÃO, STREAMING E ESTATÍSTICAS DE TOKENS
    # =========================================================================
    def click_send_request(self) -> None:
        """Clica no botão 'Enviar Requisição' do painel principal."""
        self.click(self.SEND_REQUEST_BTN)

    def get_send_button_text(self) -> str:
        """Retorna o texto atual do botão de envio ('Enviar Requisição' ou 'Enviando...')."""
        return self.get_text(self.SEND_REQUEST_BTN)

    def wait_left_sending_state(self) -> str:
        """
        Aguarda explicitamente o botão principal mudar para 'Enviando...' logo
        após o clique e retorna o texto observado.
        """
        wait = WebDriverWait(self.driver, 5, poll_frequency=0.1)
        wait.until(lambda d: self.get_send_button_text() == "Enviando...")
        return self.get_send_button_text()

    def wait_left_response_complete(self) -> str:
        """
        Aguarda o término completo do streaming no painel esquerdo
        (`data-state="done"` e bloco de uso de tokens visível) e retorna o texto.
        """
        wait = WebDriverWait(
            self.driver,
            CONSOLE_STREAMING_TIMEOUT,
            poll_frequency=0.25,
            ignored_exceptions=(StaleElementReferenceException,),
        )
        wait.until(
            lambda d: d.find_element(*self.LEFT_RESPONSE_CONTENT).get_attribute("data-state")
            == "done"
            and d.find_element(*self.LEFT_TOKEN_USAGE).is_displayed()
        )
        return self.get_left_response_text()

    def get_left_response_text(self) -> str:
        """Retorna o conteúdo textual atual do painel de resposta esquerdo."""
        return self.get_text(self.LEFT_RESPONSE_CONTENT)

    def get_left_token_usage(self) -> Dict[str, object]:
        """
        Lê as estatísticas de uso de tokens do painel esquerdo e retorna:
        - `visible`: bool indicando visibilidade do bloco
        - `full_text`: texto completo (contém Prompt Tokens, Completion Tokens, Total Tokens)
        - `prompt_tokens`, `completion_tokens`, `total_tokens`: inteiros
        """
        container = self.wait_visible(self.LEFT_TOKEN_USAGE)
        return {
            "visible": container.is_displayed(),
            "full_text": container.text.strip(),
            "prompt_tokens": int(self.get_text(self.LEFT_PROMPT_TOKENS)),
            "completion_tokens": int(self.get_text(self.LEFT_COMPLETION_TOKENS)),
            "total_tokens": int(self.get_text(self.LEFT_TOTAL_TOKENS)),
        }

    # =========================================================================
    # COMPARAÇÃO EM TELA DIVIDIDA (PAINEL DIREITO)
    # =========================================================================
    def enable_split_compare(self) -> None:
        """Ativa o modo 'Comparação Dividida' e aguarda o segundo painel abrir."""
        self.click(self.SPLIT_COMPARE_BTN)
        self.wait_visible(self.RIGHT_RESPONSE_PANEL)

    def select_right_server(self, server_name: str) -> None:
        """Seleciona o servidor do segundo painel no modo de comparação dividida."""
        self.select_by_partial_text(self.RIGHT_SERVER_SELECT, server_name)

    def click_right_send_request(self) -> None:
        """Clica no botão 'Enviar Requisição' do segundo painel."""
        self.click(self.RIGHT_SEND_BTN)

    def wait_right_response_complete(self) -> str:
        """Aguarda a conclusão do streaming no painel direito e retorna a resposta."""
        wait = WebDriverWait(
            self.driver,
            CONSOLE_STREAMING_TIMEOUT,
            poll_frequency=0.25,
            ignored_exceptions=(StaleElementReferenceException,),
        )
        wait.until(
            lambda d: d.find_element(*self.RIGHT_RESPONSE_CONTENT).get_attribute("data-state")
            == "done"
            and d.find_element(*self.RIGHT_TOKEN_USAGE).is_displayed()
        )
        return self.get_right_response_text()

    def get_right_response_text(self) -> str:
        """Retorna o conteúdo textual atual do painel de resposta direito."""
        return self.get_text(self.RIGHT_RESPONSE_CONTENT)

    # =========================================================================
    # PREDEFINIÇÕES (PRESETS)
    # =========================================================================
    def save_as_preset(self, name: str, tag: str = "") -> str:
        """
        Abre o modal 'Salvar como Predefinição', informa nome e etiqueta, salva
        e retorna a mensagem toast de confirmação.
        """
        self.click(self.SAVE_PRESET_BTN)
        self.wait_visible(self.PRESET_NAME_INPUT)
        self.type_text(self.PRESET_NAME_INPUT, name)
        if tag:
            self.type_text(self.PRESET_TAG_INPUT, tag)
        self.click(self.PRESET_MODAL_SAVE_BTN)
        self.wait_invisible(self.PRESET_MODAL)
        return self.wait_for_toast(
            expected_substring="Predefinição salva",
            toast_locator=self.TOAST_SUCCESS,
            form_error_locator=self.PRESET_FORM_ERROR,
        )

    def get_preset_options(self) -> List[str]:
        """Retorna os nomes de todas as opções presentes no menu suspenso de predefinições."""
        return self.get_select_options(self.PRESET_SELECT)

    def select_preset(self, preset_name: str) -> None:
        """Seleciona uma predefinição pelo nome no dropdown e aguarda aplicação."""
        self.select_by_visible_text(self.PRESET_SELECT, preset_name)

    # =========================================================================
    # BARRA LATERAL DE HISTÓRICO DE REQUISIÇÕES
    # =========================================================================
    def get_history_count(self) -> int:
        """Retorna a quantidade atual de registros exibidos na barra lateral de histórico."""
        return len(self.find_elements_fast(self.HISTORY_ITEMS))

    def wait_history_count(self, expected_count: int) -> None:
        """Aguarda explicitamente o histórico exibir exatamente `expected_count` registros."""
        self.wait.until(lambda d: self.get_history_count() == expected_count)

    def get_history_ids(self) -> List[str]:
        """Retorna a lista de `data-history-id` dos itens atualmente visíveis no histórico."""
        for _ in range(3):
            with suppress(StaleElementReferenceException):
                items = self.find_elements_fast(self.HISTORY_ITEMS)
                return [item.get_attribute("data-history-id") for item in items]
        return []

    def get_history_messages(self) -> List[str]:
        """Retorna a lista com as mensagens de usuário de cada registro visível no histórico."""
        for _ in range(3):
            with suppress(StaleElementReferenceException):
                items = self.find_elements_fast(self.HISTORY_ITEMS)
                return [
                    item.find_element(*self.HISTORY_ITEM_MESSAGE).text.strip()
                    for item in items
                ]
        return []

    @staticmethod
    def _history_item_locator(history_id: str):
        return (By.CSS_SELECTOR, f'.history-item[data-history-id="{history_id}"]')

    def _get_history_item(self, history_id: str) -> WebElement:
        return self.wait_visible(self._history_item_locator(history_id))

    def click_favorite_history_item(self, history_id: str) -> None:
        """Clica no botão Favorito (estrela) do registro de histórico especificado."""
        item = self._get_history_item(history_id)
        item.find_element(*self.HISTORY_ITEM_FAV_BTN).click()
        self.wait.until(lambda d: self.is_history_item_favorited(history_id))

    def is_history_item_favorited(self, history_id: str) -> bool:
        """Retorna True se o ícone de estrela de favorito estiver visível no item."""
        for _ in range(3):
            with suppress(StaleElementReferenceException):
                item = self._get_history_item(history_id)
                icons = self.find_elements_fast(self.HISTORY_ITEM_FAV_ICON, root=item)
                return any(icon.is_displayed() for icon in icons)
        return False

    def delete_history_item(self, history_id: str) -> None:
        """Exclui o registro de histórico informado e aguarda ele desaparecer da lista."""
        item = self._get_history_item(history_id)
        item.find_element(*self.HISTORY_ITEM_DELETE_BTN).click()
        self.wait.until(lambda d: history_id not in self.get_history_ids())

    def search_history(self, query: str) -> None:
        """Digita um termo na caixa de pesquisa da barra lateral de histórico."""
        self.type_text(self.HISTORY_SEARCH_INPUT, query)

    def click_first_history_item_to_restore(self) -> None:
        """
        Clica no primeiro registro visível do histórico (na área do texto da
        mensagem, fora dos botões de favorito/excluir) para restaurar seus parâmetros.
        """
        first_msg = (By.CSS_SELECTOR, "#history-list .history-item:first-child .history-message")
        self.click(first_msg)
