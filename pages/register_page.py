# -*- coding: utf-8 -*-
"""
Page Object da Página de Registro (pages/register_page.py)
==========================================================
Encapsula todos os seletores (locators) e ações da tela `/register` (cadastro
de novo usuário) da Plataforma de Gerenciamento de IA.

Responsabilidades:
- Abrir a página de registro e preencher os campos do formulário.
- Alternar a visibilidade das senhas (botões 'Mostrar' em Inserir senha e
  Redigitar senha), validando a mudança de tipo do campo se necessário.
- Submeter o formulário e ler cada mensagem de validação individualmente
  (usuário duplicado, formato de e-mail inválido, força da senha, confirmação).
"""

from selenium.webdriver.common.by import By

from pages.base_page import BasePage
from utils.config import REGISTER_URL


class RegisterPage(BasePage):
    """Page Object da tela de cadastro de usuário (`/register`)."""

    # =========================================================================
    # URL E LOCATORS (SELETORES DA PÁGINA DE CADASTRO)
    # =========================================================================
    URL = REGISTER_URL

    # Campos do formulário de cadastro
    USERNAME_INPUT = (By.ID, "reg-username")
    EMAIL_INPUT = (By.ID, "reg-email")
    PASSWORD_INPUT = (By.ID, "reg-password")
    CONFIRM_PASSWORD_INPUT = (By.ID, "reg-confirm-password")

    # Botões de exibição de senha e envio do cadastro
    TOGGLE_PASSWORD_BTN = (By.ID, "toggle-reg-password")
    TOGGLE_CONFIRM_PASSWORD_BTN = (By.ID, "toggle-reg-confirm-password")
    REGISTER_BUTTON = (By.ID, "register-btn")
    GO_LOGIN_LINK = (By.ID, "go-login")

    # Mensagens de erro de validação vinculadas a cada campo
    USERNAME_ERROR = (By.ID, "username-error")
    EMAIL_ERROR = (By.ID, "email-error")
    PASSWORD_ERROR = (By.ID, "password-error")
    CONFIRM_PASSWORD_ERROR = (By.ID, "confirm-password-error")

    # =========================================================================
    # NAVEGAÇÃO
    # =========================================================================
    def open(self) -> None:
        """Abre a página de registro e aguarda o formulário carregar."""
        self.open_url(self.URL)
        self.wait_visible(self.USERNAME_INPUT)

    # =========================================================================
    # AÇÕES NOS CAMPOS E BOTÕES
    # =========================================================================
    def enter_username(self, username: str) -> None:
        """Preenche o campo 'Nome de usuário'."""
        self.type_text(self.USERNAME_INPUT, username)

    def enter_email(self, email: str) -> None:
        """Preenche o campo 'E-mail'."""
        self.type_text(self.EMAIL_INPUT, email)

    def enter_password(self, password: str) -> None:
        """Preenche o campo 'Senha'."""
        self.type_text(self.PASSWORD_INPUT, password)

    def enter_confirm_password(self, password: str) -> None:
        """Preenche o campo 'Confirmar senha' (Redigitar senha)."""
        self.type_text(self.CONFIRM_PASSWORD_INPUT, password)

    def click_show_passwords(self) -> None:
        """
        Clica nos botões 'Mostrar' tanto no campo 'Inserir senha' quanto no
        campo 'Redigitar senha', conforme especificado nos casos de teste 03 e 04.
        """
        self.click(self.TOGGLE_PASSWORD_BTN)
        self.click(self.TOGGLE_CONFIRM_PASSWORD_BTN)

    def click_register(self) -> None:
        """Clica no botão 'Registrar' para disparar a validação/envio."""
        self.click(self.REGISTER_BUTTON)

    # =========================================================================
    # LEITURA DE MENSAGENS DE ERRO DE VALIDAÇÃO
    # =========================================================================
    def get_username_error(self) -> str:
        """Retorna a mensagem de erro exibida no campo Nome de usuário."""
        return self.get_text(self.USERNAME_ERROR)

    def get_email_error(self) -> str:
        """Retorna a mensagem de erro exibida no campo E-mail."""
        return self.get_text(self.EMAIL_ERROR)

    def get_password_error(self) -> str:
        """Retorna o aviso de força exibido no campo Senha."""
        return self.get_text(self.PASSWORD_ERROR)

    def get_confirm_password_error(self) -> str:
        """Retorna a mensagem de erro exibida no campo Confirmar senha."""
        return self.get_text(self.CONFIRM_PASSWORD_ERROR)
