# -*- coding: utf-8 -*-
"""
Page Object de Gerenciamento de Token (pages/token_management_page.py)
======================================================================
Encapsula todos os seletores (locators) e ações da tela `/tokens`:
- Solicitação de novos tokens de API (seleção de servidor, escopo de permissão
  e período de validade).
- Cópia de token para a área de transferência.
- Revogação de tokens com caixa de diálogo de confirmação.
- Identificação de tokens com aviso de expiração ('Expiring Soon') e renovação
  do período de validade.

Casos de teste atendidos:
- `test_12_apply_token`
- `test_13_copy_token`
- `test_14_revoke_token`
- `test_19_login_create_server_token_logout`
- `test_20_token_expiry_warning_and_renewal`
"""

from contextlib import suppress
from typing import Dict, Optional, Tuple

from selenium.common.exceptions import (
    StaleElementReferenceException,
    TimeoutException,
)
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webelement import WebElement

from pages.base_page import BasePage
from utils.config import TOKENS_URL


class TokenManagementPage(BasePage):
    """Page Object da página de Gerenciamento de Token (`/tokens`)."""

    # =========================================================================
    # URL E LOCATORS (SELETORES DE GERENCIAMENTO DE TOKEN)
    # =========================================================================
    URL = TOKENS_URL

    # Cabeçalho da tabela e botão principal
    APPLY_TOKEN_BTN = (By.ID, "apply-token-btn")
    TOKEN_TOTAL_LABEL = (By.ID, "token-total")
    TOKEN_TABLE = (By.ID, "token-table")
    TOKEN_ROWS = (By.CSS_SELECTOR, "tr.token-row")

    # Seletores internos de cada linha <tr> da tabela de tokens
    ROW_TOKEN_CODE = (By.CSS_SELECTOR, ".col-token code.token")
    ROW_SERVER = (By.CSS_SELECTOR, ".col-server")
    ROW_VALIDITY = (By.CSS_SELECTOR, ".col-validity")
    ROW_EXPIRES = (By.CSS_SELECTOR, ".col-expires")
    ROW_STATUS_BADGE = (By.CSS_SELECTOR, ".col-status .status-badge")
    ROW_EXPIRING_TAG = (By.CSS_SELECTOR, ".col-status .expiring-tag")
    BTN_COPY = (By.CSS_SELECTOR, ".btn-copy")
    BTN_RENEW = (By.CSS_SELECTOR, ".btn-renew")
    BTN_REVOKE = (By.CSS_SELECTOR, ".btn-revoke")

    # Modal de solicitação de novo token (#token-modal)
    TOKEN_MODAL = (By.ID, "token-modal")
    TOKEN_FORM_ERROR = (By.ID, "token-form-error")
    TOKEN_SERVER_SELECT = (By.ID, "token-server")
    SCOPE_READ_CHECKBOX = (By.ID, "scope-read")
    SCOPE_WRITE_CHECKBOX = (By.ID, "scope-write")
    SCOPE_ADMIN_CHECKBOX = (By.ID, "scope-admin")
    TOKEN_VALIDITY_SELECT = (By.ID, "token-validity")
    TOKEN_MODAL_OK_BTN = (By.ID, "token-modal-ok")
    TOKEN_MODAL_CANCEL_BTN = (By.ID, "token-modal-cancel")

    # Modal de renovação de token (#renew-modal)
    RENEW_MODAL = (By.ID, "renew-modal")
    RENEW_VALIDITY_SELECT = (By.ID, "renew-validity")
    RENEW_CONFIRM_BTN = (By.ID, "renew-modal-confirm")
    RENEW_CANCEL_BTN = (By.ID, "renew-modal-cancel")

    # Mapeamento amigável de nomes de escopo (PT/EN) para seus checkboxes
    SCOPE_MAP = {
        "read": SCOPE_READ_CHECKBOX,
        "leitura": SCOPE_READ_CHECKBOX,
        "write": SCOPE_WRITE_CHECKBOX,
        "escrita": SCOPE_WRITE_CHECKBOX,
        "admin": SCOPE_ADMIN_CHECKBOX,
    }

    # =========================================================================
    # NAVEGAÇÃO
    # =========================================================================
    def navigate_via_menu(self) -> None:
        """Clica em 'Gerenciamento de Token' na sidebar e aguarda a tabela."""
        self.click(self.NAV_TOKENS)
        self.wait_url_contains("/tokens")
        self.wait_present(self.TOKEN_ROWS)

    # =========================================================================
    # SOLICITAÇÃO DE NOVO TOKEN (MODAL #token-modal)
    # =========================================================================
    def open_apply_token_modal(self) -> None:
        """Clica no botão '+ Solicitar Token' e aguarda o modal abrir."""
        self.click(self.APPLY_TOKEN_BTN)
        self.wait_visible(self.TOKEN_SERVER_SELECT)

    def select_associated_server(self, server_name: str) -> None:
        """Seleciona o servidor associado no dropdown do modal de token."""
        self.select_by_visible_text(self.TOKEN_SERVER_SELECT, server_name)

    def select_permission_scope(self, scope_name: str) -> None:
        """
        Marca o checkbox do escopo de permissão informado ('read'/'leitura',
        'write'/'escrita' ou 'admin') caso ainda não esteja marcado.
        """
        key = scope_name.strip().lower()
        if key not in self.SCOPE_MAP:
            raise ValueError(
                f"Escopo inválido: '{scope_name}'. Use: {list(self.SCOPE_MAP.keys())}"
            )
        checkbox = self.wait_clickable(self.SCOPE_MAP[key])
        if not checkbox.is_selected():
            checkbox.click()

    def select_validity_period(self, days: int) -> None:
        """Seleciona o período de validade em dias (ex.: 15, 30, 45, 60)."""
        self.select_by_value(self.TOKEN_VALIDITY_SELECT, str(days))

    def submit_apply_token(self) -> None:
        """Clica no botão 'OK' para confirmar a solicitação do token."""
        self.click(self.TOKEN_MODAL_OK_BTN)

    def apply_token(self, server_name: str, scope: str, validity_days: int) -> None:
        """Fluxo completo de alto nível para solicitar um novo token."""
        self.open_apply_token_modal()
        self.select_associated_server(server_name)
        self.select_permission_scope(scope)
        self.select_validity_period(validity_days)
        self.submit_apply_token()

    # =========================================================================
    # LEITURA E LOCALIZAÇÃO NA TABELA DE TOKENS
    # =========================================================================
    def get_token_count(self) -> int:
        """Retorna a quantidade total de registros atualmente na tabela de tokens."""
        return len(self.find_elements_fast(self.TOKEN_ROWS))

    def wait_for_token_count(self, expected_count: int) -> None:
        """Aguarda explicitamente a tabela atingir `expected_count` registros."""
        self.wait.until(lambda d: self.get_token_count() == expected_count)

    @staticmethod
    def _row_by_id_locator(token_id: str):
        return (By.CSS_SELECTOR, f'tr.token-row[data-token-id="{token_id}"]')

    def get_first_row(self) -> WebElement:
        """
        Retorna a primeira linha da tabela de tokens.
        Como a API ordena tokens por data de criação decrescente, um token
        recém-criado sempre aparece na primeira posição.
        """
        return self.wait_visible((By.CSS_SELECTOR, "tr.token-row:first-child"))

    def get_row_by_id(self, token_id: str) -> WebElement:
        """Retorna o elemento `<tr>` correspondente ao `data-token-id` informado."""
        return self.wait_visible(self._row_by_id_locator(token_id))

    def get_row_by_server_name(
        self, server_name: str, status_attr: Optional[str] = None
    ) -> WebElement:
        """
        Localiza a linha do token cujo servidor associado seja `server_name`.
        Opcionalmente filtra pelo atributo `data-status` (ex.: 'active').
        """
        selector = f'tr.token-row[data-server-name="{server_name}"]'
        if status_attr:
            selector += f'[data-status="{status_attr}"]'
        return self.wait_visible((By.CSS_SELECTOR, selector))

    def get_token_id_by_server(
        self, server_name: str, status_attr: Optional[str] = None
    ) -> str:
        """Retorna o `data-token-id` do token associado ao servidor informado."""
        row = self.get_row_by_server_name(server_name, status_attr=status_attr)
        return row.get_attribute("data-token-id")

    def get_expiring_soon_token_id(self) -> str:
        """
        Localiza o token marcado com a etiqueta amarela de aviso 'Expiring Soon'
        e retorna seu `data-token-id`.
        """
        locator = (
            By.XPATH,
            "//tr[contains(@class, 'token-row')]"
            "[.//span[contains(@class, 'expiring-tag') and normalize-space()='Expiring Soon']]",
        )
        row = self.wait_visible(locator)
        return row.get_attribute("data-token-id")

    def get_row_info(self, row: WebElement) -> Dict[str, str]:
        """
        Extrai um dicionário estruturado com os principais dados de uma linha
        da tabela de tokens (id, servidor, validade, expiração, status e aviso).
        """
        expiring_tags = self.find_elements_fast(self.ROW_EXPIRING_TAG, root=row)
        return {
            "id": row.get_attribute("data-token-id"),
            "server": row.find_element(*self.ROW_SERVER).text.strip(),
            "validity": row.find_element(*self.ROW_VALIDITY).text.strip(),
            "expires": row.find_element(*self.ROW_EXPIRES).text.strip(),
            "status": row.find_element(*self.ROW_STATUS_BADGE).text.strip(),
            "expiring_soon": any(tag.is_displayed() for tag in expiring_tags),
        }

    def get_token_info_by_id(self, token_id: str) -> Dict[str, str]:
        """Retorna o dicionário de informações do token identificado por `token_id`."""
        for _ in range(3):
            with suppress(StaleElementReferenceException):
                return self.get_row_info(self.get_row_by_id(token_id))
        return self.get_row_info(self.get_row_by_id(token_id))

    def get_first_token_info(self) -> Dict[str, str]:
        """Retorna o dicionário de informações do token mais recente (primeira linha)."""
        for _ in range(3):
            with suppress(StaleElementReferenceException):
                return self.get_row_info(self.get_first_row())
        return self.get_row_info(self.get_first_row())

    def get_token_status_badge_color(self, token_id: str) -> Tuple[str, str]:
        """Retorna as cores CSS `(background-color, color)` do selo de status do token."""
        row = self.get_row_by_id(token_id)
        badge = row.find_element(*self.ROW_STATUS_BADGE)
        return self.get_element_colors(badge)

    def wait_until_token_status_is(self, token_id: str, expected_status: str) -> None:
        """Aguarda explicitamente o status do token mudar para `expected_status`."""
        self.wait.until(
            lambda d: self.get_token_info_by_id(token_id)["status"] == expected_status
        )

    def wait_until_token_validity_is(self, token_id: str, expected_validity: str) -> None:
        """Aguarda explicitamente o período de validade do token atualizar na tabela."""
        self.wait.until(
            lambda d: self.get_token_info_by_id(token_id)["validity"] == expected_validity
        )

    # =========================================================================
    # AÇÕES NAS LINHAS (COPIAR, REVOGAR E RENOVAR)
    # =========================================================================
    def click_copy_by_token_id(self, token_id: str) -> None:
        """Clica no botão 'Copiar' do token identificado por `token_id`."""
        row = self.get_row_by_id(token_id)
        row.find_element(*self.BTN_COPY).click()

    def click_copy_by_server_name(self, server_name: str) -> None:
        """Clica no botão 'Copiar' do token associado ao servidor `server_name`."""
        row = self.get_row_by_server_name(server_name, status_attr="active")
        row.find_element(*self.BTN_COPY).click()

    def click_revoke_by_token_id(self, token_id: str) -> None:
        """Clica no botão 'Revogar' e aguarda o diálogo de confirmação abrir."""
        row = self.get_row_by_id(token_id)
        row.find_element(*self.BTN_REVOKE).click()
        self.wait_confirm_dialog_open()

    def click_renew_by_token_id(self, token_id: str) -> None:
        """Clica no botão 'Renovar Token' e aguarda o modal de renovação abrir."""
        row = self.get_row_by_id(token_id)
        row.find_element(*self.BTN_RENEW).click()
        self.wait_visible(self.RENEW_VALIDITY_SELECT)

    def renew_token(self, token_id: str, new_validity_days: int) -> None:
        """Abre o modal de renovação, define a nova validade em dias e confirma."""
        self.click_renew_by_token_id(token_id)
        self.select_by_value(self.RENEW_VALIDITY_SELECT, str(new_validity_days))
        self.click(self.RENEW_CONFIRM_BTN)
        self.wait_invisible(self.RENEW_MODAL)

    # =========================================================================
    # NOTIFICAÇÕES TOAST DO MÓDULO DE TOKENS
    # =========================================================================
    def get_toast_message(self, expected_substring: Optional[str] = None) -> str:
        """Aguarda e retorna o texto da notificação toast de sucesso do módulo."""
        return self.wait_for_toast(
            expected_substring=expected_substring,
            toast_locator=self.TOAST_SUCCESS,
            form_error_locator=self.TOKEN_FORM_ERROR,
        )
