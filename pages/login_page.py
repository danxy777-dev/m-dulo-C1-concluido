# -*- coding: utf-8 -*-
"""
Page Object da Página de Login (pages/login_page.py)
====================================================
Encapsula todos os seletores (locators) e ações da tela `/login` da Plataforma
de Gerenciamento de IA.

Responsabilidades:
- Abrir a página de login e aguardar o formulário estar pronto.
- Preencher nome de usuário, senha e acionar o botão Login.
- Executar o fluxo completo de login (incluindo login rápido como admin).
- Ler a mensagem de erro exibida em tentativas com credenciais inválidas.
- Confirmar carregamento da tela de login após logout ou redirecionamento.
"""

from selenium.webdriver.common.by import By

from pages.base_page import BasePage
from utils.config import ADMIN_PASSWORD, ADMIN_USERNAME, LOGIN_URL


class LoginPage(BasePage):
    """Page Object da tela de autenticação (`/login`)."""

    # =========================================================================
    # URL E LOCATORS (SELETORES DA PÁGINA DE LOGIN)
    # =========================================================================
    URL = LOGIN_URL

    LOGIN_FORM = (By.ID, "login-form")
    USERNAME_INPUT = (By.ID, "username")
    PASSWORD_INPUT = (By.ID, "password")
    TOGGLE_PASSWORD_BTN = (By.ID, "toggle-login-password")
    LOGIN_BUTTON = (By.ID, "login-btn")
    ERROR_MESSAGE = (By.ID, "login-error")
    GO_REGISTER_LINK = (By.ID, "go-register")

    # =========================================================================
    # NAVEGAÇÃO E VERIFICAÇÃO DE CARREGAMENTO
    # =========================================================================
    def open(self) -> None:
        """Abre a página de login e aguarda o campo de usuário ficar visível."""
        self.open_url(self.URL)
        self.wait_visible(self.USERNAME_INPUT)

    def wait_until_loaded(self) -> None:
        """Aguarda o redirecionamento para `/login` e a exibição do formulário."""
        self.wait_url_contains("/login")
        self.wait_visible(self.LOGIN_FORM)

    def is_on_login_page(self) -> bool:
        """Retorna True se a URL atual for `/login` e o formulário estiver visível."""
        return "/login" in self.current_url and self.is_visible(self.LOGIN_FORM)

    # =========================================================================
    # AÇÕES NOS CAMPOS E BOTÕES
    # =========================================================================
    def enter_username(self, username: str) -> None:
        """Preenche o campo 'Nome de usuário'."""
        self.type_text(self.USERNAME_INPUT, username)

    def enter_password(self, password: str) -> None:
        """Preenche o campo 'Senha'."""
        self.type_text(self.PASSWORD_INPUT, password)

    def click_login(self) -> None:
        """Clica no botão 'Login'."""
        self.click(self.LOGIN_BUTTON)

    def login(self, username: str, password: str) -> None:
        """Executa o fluxo completo de preenchimento e envio de credenciais."""
        self.enter_username(username)
        self.enter_password(password)
        self.click_login()

    def login_as_admin(self) -> None:
        """
        Abre a página de login, autentica com as credenciais do administrador
        e aguarda a saída da rota `/login` (navegação concluída para o sistema).
        """
        self.open()
        self.login(ADMIN_USERNAME, ADMIN_PASSWORD)
        self.wait_url_not_contains("/login")

    def go_to_register(self) -> None:
        """Navega para a tela de Registro pelo link no rodapé do cartão."""
        self.click(self.GO_REGISTER_LINK)
        self.wait_url_contains("/register")

    # =========================================================================
    # LEITURA DE MENSAGENS DE ERRO
    # =========================================================================
    def get_error_message(self) -> str:
        """Aguarda e retorna o texto da mensagem de erro exibida no login."""
        return self.get_text(self.ERROR_MESSAGE)
