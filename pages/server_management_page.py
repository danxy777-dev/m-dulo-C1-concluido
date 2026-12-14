# -*- coding: utf-8 -*-
"""
Page Object de Gerenciamento de Servidor (pages/server_management_page.py)
==========================================================================
Encapsula todos os seletores (locators), ações de CRUD, controle de energia
(Iniciar/Parar), pesquisa em tempo real e validações de estado da página
`/servers`.

Casos de teste atendidos:
- `test_07_create_server`
- `test_08_start_server`
- `test_09_stop_server`
- `test_10_edit_server`
- `test_11_delete_server`
- `test_19_login_create_server_token_logout` (fluxo de integração)
"""

from contextlib import suppress
from typing import List, Optional, Tuple

from selenium.common.exceptions import (
    StaleElementReferenceException,
    TimeoutException,
)
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support.ui import WebDriverWait

from pages.base_page import BasePage
from utils.config import SERVERS_URL


class ServerManagementPage(BasePage):
    """Page Object da página de Gerenciamento de Servidor (`/servers`)."""

    # =========================================================================
    # URL E LOCATORS (SELETORES DE GERENCIAMENTO DE SERVIDOR)
    # =========================================================================
    URL = SERVERS_URL

    # Barra de ferramentas superior (pesquisa, contagem e criação)
    CREATE_SERVER_BTN = (By.ID, "create-server-btn")
    SEARCH_INPUT = (By.ID, "server-search")
    SERVER_TOTAL_LABEL = (By.ID, "server-total")

    # Modal de criação e edição de servidor
    SERVER_MODAL = (By.ID, "server-modal")
    SERVER_FORM_ERROR = (By.ID, "server-form-error")
    SERVER_NAME_INPUT = (By.ID, "server-name")
    SERVER_TYPE_SELECT = (By.ID, "server-type")
    SERVER_MODEL_INPUT = (By.ID, "server-model")
    SERVER_CONFIG_INPUT = (By.ID, "server-config")
    SERVER_DESCRIPTION_INPUT = (By.ID, "server-description")
    MODAL_SUBMIT_BTN = (By.ID, "server-modal-submit")
    MODAL_CANCEL_BTN = (By.ID, "server-modal-cancel")

    # Tabela de servidores e seletores relativos internos de cada linha <tr>
    SERVER_TABLE = (By.ID, "server-table")
    SERVER_ROWS = (By.CSS_SELECTOR, "tr.server-row")
    ROW_DESCRIPTION = (By.CSS_SELECTOR, ".col-description")
    ROW_STATUS_BADGE = (By.CSS_SELECTOR, ".status-badge")
    ROW_ACTION_BUTTONS = (By.CSS_SELECTOR, ".actions button")
    BTN_START = (By.CSS_SELECTOR, ".btn-start")
    BTN_STOP = (By.CSS_SELECTOR, ".btn-stop")
    BTN_EDIT = (By.CSS_SELECTOR, ".btn-edit")
    BTN_DELETE = (By.CSS_SELECTOR, ".btn-delete")

    # =========================================================================
    # NAVEGAÇÃO E ABERTURA DO MODAL
    # =========================================================================
    def navigate_via_menu(self) -> None:
        """Clica em 'Gerenciamento de Servidor' na sidebar e aguarda a tabela."""
        self.click(self.NAV_SERVERS)
        self.wait_url_contains("/servers")
        self.wait_present(self.SERVER_ROWS)

    def open_create_modal(self) -> None:
        """Clica em '+ Criar Servidor' e aguarda o formulário do modal abrir."""
        self.click(self.CREATE_SERVER_BTN)
        self.wait_visible(self.SERVER_NAME_INPUT)

    # =========================================================================
    # PREENCHIMENTO E ENVIO DO FORMULÁRIO DE SERVIDOR (CRIAR / EDITAR)
    # =========================================================================
    def fill_server_form(
        self,
        name: Optional[str] = None,
        server_type: Optional[str] = None,
        model: Optional[str] = None,
        config: Optional[str] = None,
        description: Optional[str] = None,
    ) -> None:
        """
        Preenche apenas os campos fornecidos no modal de criação/edição.
        Campos deixados como `None` permanecem inalterados (útil na edição).
        """
        if name is not None:
            self.type_text(self.SERVER_NAME_INPUT, name)
        if server_type is not None:
            self.select_by_value(self.SERVER_TYPE_SELECT, server_type)
        if model is not None:
            self.type_text(self.SERVER_MODEL_INPUT, model)
        if config is not None:
            self.type_text(self.SERVER_CONFIG_INPUT, config)
        if description is not None:
            self.type_text(self.SERVER_DESCRIPTION_INPUT, description)

    def submit_modal(self) -> None:
        """Clica em 'Confirmar' (criação) ou 'Salvar' (edição) no modal."""
        self.click(self.MODAL_SUBMIT_BTN)

    def cancel_modal(self) -> None:
        """Fecha o modal clicando em 'Cancelar'."""
        self.click(self.MODAL_CANCEL_BTN)

    def create_server(
        self,
        name: str,
        server_type: str = "LLM",
        model: str = "",
        config: str = "",
        description: str = "",
    ) -> None:
        """Fluxo completo de alto nível: abre modal, preenche e confirma criação."""
        self.open_create_modal()
        self.fill_server_form(
            name=name,
            server_type=server_type,
            model=model,
            config=config,
            description=description,
        )
        self.submit_modal()

    # =========================================================================
    # PESQUISA E NOTIFICAÇÕES (TOAST)
    # =========================================================================
    def search_server(self, text: str) -> None:
        """Digita um termo na caixa de pesquisa de servidores."""
        self.type_text(self.SEARCH_INPUT, text)

    def get_toast_message(self, expected_substring: Optional[str] = None) -> str:
        """Aguarda e retorna a mensagem toast de sucesso da operação de servidor."""
        return self.wait_for_toast(
            expected_substring=expected_substring,
            toast_locator=self.TOAST_SUCCESS,
            form_error_locator=self.SERVER_FORM_ERROR,
        )

    # =========================================================================
    # LOCALIZAÇÃO E LEITURA DE DADOS NA TABELA DE SERVIDORES
    # =========================================================================
    @staticmethod
    def _row_locator(server_name: str):
        """Monta o seletor CSS exato para a linha do servidor pelo atributo data-server-name."""
        return (By.CSS_SELECTOR, f'tr.server-row[data-server-name="{server_name}"]')

    def get_row_by_name(self, server_name: str) -> WebElement:
        """Localiza e retorna o elemento `<tr>` correspondente ao nome do servidor."""
        try:
            return self.wait_visible(self._row_locator(server_name))
        except TimeoutException:
            disponiveis = self.get_all_server_names()
            raise AssertionError(
                f"Servidor '{server_name}' não encontrado na tabela. "
                f"Disponíveis: {disponiveis}"
            )

    def get_all_server_names(self) -> List[str]:
        """Retorna a lista de todos os nomes de servidores atualmente visíveis."""
        for _ in range(3):
            with suppress(StaleElementReferenceException):
                rows = self.find_elements_fast(self.SERVER_ROWS)
                return [row.get_attribute("data-server-name") for row in rows]
        return []

    def get_server_count(self) -> int:
        """Retorna a quantidade de linhas de servidor atualmente visíveis na tabela."""
        return len(self.find_elements_fast(self.SERVER_ROWS))

    def is_server_present(self, server_name: str) -> bool:
        """Retorna True se o servidor informado estiver listado na tabela atual."""
        return server_name in self.get_all_server_names()

    def get_first_server_name_by_status(self, status_text: str) -> str:
        """Localiza o primeiro servidor cujo selo exiba `status_text` e retorna seu nome."""
        locator = (
            By.XPATH,
            "//tr[contains(@class, 'server-row')]"
            f"[.//span[contains(@class, 'status-badge') and normalize-space()='{status_text}']]",
        )
        row = self.wait_visible(locator)
        return row.get_attribute("data-server-name")

    def get_server_status(self, server_name: str) -> str:
        """Retorna o texto do selo de status do servidor (ex.: 'Parado', 'Em execução')."""
        row = self.get_row_by_name(server_name)
        return row.find_element(*self.ROW_STATUS_BADGE).text.strip()

    def get_server_status_badge_color(self, server_name: str) -> Tuple[str, str]:
        """Retorna a tupla CSS `(background-color, color)` do selo de status do servidor."""
        row = self.get_row_by_name(server_name)
        badge = row.find_element(*self.ROW_STATUS_BADGE)
        return self.get_element_colors(badge)

    def get_server_description(self, server_name: str) -> str:
        """Retorna o texto exibido na coluna 'Descrição' do servidor informado."""
        row = self.get_row_by_name(server_name)
        return row.find_element(*self.ROW_DESCRIPTION).text.strip()

    def get_power_button_text(self, server_name: str) -> str:
        """Retorna o texto do botão de controle de energia ('Iniciar' ou 'Parar') da linha."""
        row = self.get_row_by_name(server_name)
        for btn_locator in (self.BTN_START, self.BTN_STOP):
            buttons = self.find_elements_fast(btn_locator, root=row)
            if buttons:
                return buttons[0].text.strip()
        raise AssertionError(
            f"Nenhum botão Iniciar/Parar encontrado para o servidor '{server_name}'."
        )

    def has_action_button(self, server_name: str, button_class: str) -> bool:
        """Verifica se a linha do servidor possui o botão com a classe CSS especificada."""
        row = self.get_row_by_name(server_name)
        buttons = self.find_elements_fast(self.ROW_ACTION_BUTTONS, root=row)
        return any(
            button_class in (btn.get_attribute("class") or "").split()
            for btn in buttons
        )

    # =========================================================================
    # ESPERAS EXPLÍCITAS DE TRANSIÇÃO DE ESTADO
    # =========================================================================
    def wait_until_server_present(self, server_name: str) -> None:
        """Aguarda explicitamente o servidor aparecer na listagem."""
        self.wait.until(lambda d: server_name in self.get_all_server_names())

    def wait_until_server_removed(self, server_name: str) -> None:
        """Aguarda explicitamente o servidor desaparecer da listagem."""
        self.wait.until(lambda d: server_name not in self.get_all_server_names())

    def wait_until_server_count(self, expected_count: int, timeout: int = 5) -> None:
        """Aguarda explicitamente a contagem de servidores na tabela igualar `expected_count`."""
        with suppress(TimeoutException):
            WebDriverWait(self.driver, timeout).until(
                lambda d: self.get_server_count() == expected_count
            )

    def wait_until_status_is(self, server_name: str, expected_status: str) -> None:
        """Aguarda explicitamente o selo de status do servidor mudar para `expected_status`."""
        self.wait.until(lambda d: self.get_server_status(server_name) == expected_status)

    # =========================================================================
    # AÇÕES NAS LINHAS DA TABELA
    # =========================================================================
    def click_start_server(self, server_name: str) -> None:
        """Clica no botão 'Iniciar' da linha do servidor informado."""
        row = self.get_row_by_name(server_name)
        row.find_element(*self.BTN_START).click()

    def click_stop_server(self, server_name: str) -> None:
        """Clica no botão 'Parar' e aguarda o diálogo de confirmação abrir."""
        row = self.get_row_by_name(server_name)
        row.find_element(*self.BTN_STOP).click()
        self.wait_confirm_dialog_open()

    def click_edit_server(self, server_name: str) -> None:
        """Clica no botão 'Editar' e aguarda o modal de edição abrir."""
        row = self.get_row_by_name(server_name)
        row.find_element(*self.BTN_EDIT).click()
        self.wait_visible(self.SERVER_NAME_INPUT)

    def click_delete_server(self, server_name: str) -> None:
        """Clica no botão 'Excluir' e aguarda o diálogo de confirmação abrir."""
        row = self.get_row_by_name(server_name)
        row.find_element(*self.BTN_DELETE).click()
        self.wait_confirm_dialog_open()
