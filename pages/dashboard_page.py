# -*- coding: utf-8 -*-
"""
Page Object do Dashboard e Shell Principal (pages/dashboard_page.py)
====================================================================
Encapsula os elementos da página principal `/dashboard`, da barra superior
(título da página, menu do usuário, logout) e da barra de navegação lateral
(menu completo da plataforma).

Responsabilidades:
- Verificar se a tela principal do Dashboard foi carregada corretamente.
- Ler o título da página (`#page-title`) e o nome do usuário logado no topo
  direito (`#current-username`).
- Ler todos os itens visíveis na barra de navegação lateral (`#main-nav`).
- Executar o logout pelo menu suspenso de usuário/avatar no canto superior
  direito.
- Tentar acesso direto à URL `/dashboard` (usado no `test_06_user_logout`
  para validar o bloqueio de acesso não autenticado).
"""

from typing import List

from selenium.webdriver.common.by import By

from pages.base_page import BasePage
from utils.config import DASHBOARD_URL


class DashboardPage(BasePage):
    """Page Object da página principal Dashboard e navegação global."""

    # =========================================================================
    # URL E LOCATORS (SELETORES DO DASHBOARD, TOPBAR E SIDEBAR)
    # =========================================================================
    URL = DASHBOARD_URL

    # Cabeçalho (Topbar) e menu suspenso do usuário
    PAGE_TITLE = (By.ID, "page-title")
    USER_MENU_TOGGLE = (By.ID, "user-menu-toggle")
    CURRENT_USERNAME = (By.ID, "current-username")
    USER_DROPDOWN = (By.ID, "user-dropdown")
    LOGOUT_BUTTON = (By.ID, "logout-btn")

    # Barra de navegação lateral completa
    MAIN_NAV = (By.ID, "main-nav")
    NAV_ITEMS = (By.CSS_SELECTOR, "#main-nav a.nav-item")

    # Cartões de resumo do Dashboard principal
    DASHBOARD_CARDS = (By.ID, "dashboard-cards")
    REALTIME_MONITOR = (By.ID, "realtime-monitor")

    # =========================================================================
    # NAVEGAÇÃO E CARREGAMENTO
    # =========================================================================
    def open_direct(self) -> None:
        """
        Acessa diretamente a URL `/dashboard` via barra de endereços.
        Usado para testar se usuários deslogados são redirecionados a `/login`.
        """
        self.open_url(self.URL)

    def wait_until_loaded(self) -> None:
        """Aguarda a URL `/dashboard` e o carregamento dos cartões principais."""
        self.wait_url_contains("/dashboard")
        self.wait_visible(self.PAGE_TITLE)
        self.wait_visible(self.DASHBOARD_CARDS)

    # =========================================================================
    # LEITURAS DO CABEÇALHO E MENU LATERAL
    # =========================================================================
    def get_page_title(self) -> str:
        """Retorna o texto do título `<h1>` exibido na barra superior."""
        return self.get_text(self.PAGE_TITLE)

    def get_current_username(self) -> str:
        """Retorna o nome do usuário logado exibido no canto superior direito."""
        return self.get_text(self.CURRENT_USERNAME)

    def get_navigation_menu_items(self) -> List[str]:
        """
        Retorna a lista ordenada com os textos de todos os itens visíveis na
        barra de navegação lateral (`#main-nav`).
        """
        self.wait_visible(self.MAIN_NAV)
        items = self.driver.find_elements(*self.NAV_ITEMS)
        return [item.text.strip() for item in items if item.is_displayed()]

    # =========================================================================
    # AÇÕES DO MENU DO USUÁRIO (LOGOUT)
    # =========================================================================
    def open_user_dropdown(self) -> None:
        """Clica no nome de usuário/avatar no canto superior direito para abrir o menu."""
        self.click(self.USER_MENU_TOGGLE)
        self.wait_visible(self.LOGOUT_BUTTON)

    def click_logout_button(self) -> None:
        """Clica no botão 'Logout' dentro do menu suspenso aberto."""
        self.click(self.LOGOUT_BUTTON)

    def logout(self) -> None:
        """Executa o fluxo completo de logout: abre o menu e clica em Logout."""
        self.open_user_dropdown()
        self.click_logout_button()
        self.wait_url_contains("/login")
