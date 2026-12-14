# -*- coding: utf-8 -*-
"""
Suíte de Testes Funcionais - Módulo AuthFeatures (test/auth_features.py)
========================================================================
Cobre os 6 casos de teste de autenticação, registro e logout definidos no
Módulo C1 da prova WSC2026 TP11:
  - test_01_login_correct_credentials : Login com credenciais válidas
  - test_02_login_incorrect_password  : Login com senha incorreta
  - test_03_register_duplicate_username: Registro com nome de usuário duplicado
  - test_04_register_invalid_email    : Validação de formato de e-mail
  - test_05_register_weak_password    : Validação de força de senha
  - test_06_user_logout               : Logout e proteção da rota /dashboard

Arquitetura:
- 100% aderente ao padrão POM: nenhum seletor ou WebDriverWait direto aqui.
- Todas as etapas de asserção anexam captura de tela no relatório Allure com
  nome consistente à descrição da asserção.
"""

import allure

from pages.dashboard_page import DashboardPage
from pages.login_page import LoginPage
from pages.register_page import RegisterPage
from utils.allure_helper import attach_screenshot
from utils.config import (
    ADMIN_PASSWORD,
    ADMIN_USERNAME,
    ALLURE_EPIC,
    EXPECTED_NAVIGATION_MENU,
)


@allure.epic(ALLURE_EPIC)
@allure.feature("AuthFeatures")
class TestAuthFeatures:
    """Casos de teste funcionais do módulo de Autenticação (Testes 01 a 06)."""

    # =========================================================================
    # TEST 01 - LOGIN DO USUÁRIO COM CREDENCIAIS CORRETAS
    # =========================================================================
    @allure.story("User Login - Correct Credentials")
    @allure.title("test_01_login_correct_credentials")
    def test_01_login_correct_credentials(self, driver):
        login_page = LoginPage(driver)
        dashboard_page = DashboardPage(driver)

        with allure.step("1. Navegue até a página de Login"):
            login_page.open()

        with allure.step('2. Insira "admin" no campo de entrada Nome de Usuário'):
            login_page.enter_username(ADMIN_USERNAME)

        with allure.step('3. Insira "Admin@123" no campo de entrada Senha'):
            login_page.enter_password(ADMIN_PASSWORD)

        with allure.step("4. Clique no botão Login"):
            login_page.click_login()
            dashboard_page.wait_until_loaded()

        with allure.step("Asserção 1: A página navega para a página principal do Dashboard"):
            page_title = dashboard_page.get_page_title()
            attach_screenshot(driver, "A pagina navega para a pagina principal do Dashboard")
            assert page_title == "Dashboard", f"Título esperado 'Dashboard', obtido '{page_title}'"
            assert "/dashboard" in dashboard_page.current_url

        with allure.step("Asserção 2: O nome de usuário admin é exibido no canto superior direito da página"):
            displayed_username = dashboard_page.get_current_username()
            attach_screenshot(
                driver,
                "O nome de usuario admin e exibido no canto superior direito da pagina",
            )
            assert displayed_username == ADMIN_USERNAME

        with allure.step("Asserção 3: A barra de navegação mostra o menu completo"):
            actual_menu = dashboard_page.get_navigation_menu_items()
            attach_screenshot(driver, "A barra de navegacao mostra o menu completo")
            for item in EXPECTED_NAVIGATION_MENU:
                assert item in actual_menu, f"Item ausente no menu lateral: {item}"

        with allure.step("Asserção 4: O caminho da URL não é /login"):
            attach_screenshot(driver, "O caminho da URL nao e login")
            assert "/login" not in dashboard_page.current_url

    # =========================================================================
    # TEST 02 - LOGIN DO USUÁRIO COM SENHA INCORRETA
    # =========================================================================
    @allure.story("User Login - Incorrect Password")
    @allure.title("test_02_login_incorrect_password")
    def test_02_login_incorrect_password(self, driver):
        login_page = LoginPage(driver)

        with allure.step("1. Navegue até a página de Login"):
            login_page.open()

        with allure.step('2. Insira "admin" no campo de entrada Nome de Usuário'):
            login_page.enter_username(ADMIN_USERNAME)

        with allure.step('3. Insira "WrongPassword" no campo de entrada Senha'):
            login_page.enter_password("WrongPassword")

        with allure.step("4. Clique no botão Login"):
            login_page.click_login()
            error_text = login_page.get_error_message()

        with allure.step("Asserção 1: O caminho da URL ainda é /login"):
            attach_screenshot(driver, "O caminho da URL ainda e login")
            assert "/login" in login_page.current_url

        with allure.step('Asserção 2: A mensagem de erro "Nome de usuário ou senha inválidos" é exibida'):
            attach_screenshot(
                driver,
                "A mensagem de erro Nome de usuario ou senha invalidos e exibida",
            )
            assert error_text == "Nome de usuário ou senha inválidos"

    # =========================================================================
    # TEST 03 - REGISTRO DE USUÁRIO COM NOME DE USUÁRIO DUPLICADO
    # =========================================================================
    @allure.story("User Registration - Duplicate Username")
    @allure.title("test_03_register_duplicate_username")
    def test_03_register_duplicate_username(self, driver):
        register_page = RegisterPage(driver)

        with allure.step("1. Navegue até a página de Registro"):
            register_page.open()

        with allure.step('2. Insira "admin" no campo de entrada Nome de Usuário'):
            register_page.enter_username("admin")

        with allure.step('3. Insira "test@example.com" no campo de entrada E-mail'):
            register_page.enter_email("test@example.com")

        with allure.step('4. Insira "Test@123" no campo de entrada Senha e Redigitar senha'):
            register_page.enter_password("Test@123")
            register_page.enter_confirm_password("Test@123")

        with allure.step("5. Clique no botão mostrar senha nos campos Inserir senha e Redigitar senha"):
            register_page.click_show_passwords()

        with allure.step("6. Clique no botão Registrar"):
            register_page.click_register()

        with allure.step('Asserção 1: A mensagem de erro "Nome de usuário já existe" é exibida'):
            error_text = register_page.get_username_error()
            attach_screenshot(
                driver,
                "A mensagem de erro Nome de usuario ja existe e exibida",
            )
            assert error_text == "Nome de usuário já existe"

    # =========================================================================
    # TEST 04 - REGISTRO DE USUÁRIO COM FORMATO DE E-MAIL INVÁLIDO
    # =========================================================================
    @allure.story("User Registration - Email Format Validation")
    @allure.title("test_04_register_invalid_email")
    def test_04_register_invalid_email(self, driver):
        register_page = RegisterPage(driver)

        with allure.step("1. Navegue até a página de Registro"):
            register_page.open()

        with allure.step('2. Insira "newuser" no campo de entrada Nome de usuário'):
            register_page.enter_username("newuser")

        with allure.step('3. Insira "notanemail" no campo de entrada E-mail'):
            register_page.enter_email("notanemail")

        with allure.step('4. Insira "Test@123" no campo de entrada Senha e Redigitar senha'):
            register_page.enter_password("Test@123")
            register_page.enter_confirm_password("Test@123")

        with allure.step("5. Clique no botão mostrar senha nos campos Inserir senha e Redigitar senha"):
            register_page.click_show_passwords()

        with allure.step("6. Clique no botão Registrar"):
            register_page.click_register()

        with allure.step(
            'Asserção 1: O campo de entrada de E-mail exibe o erro de formato '
            '"Por favor, insira um endereço de e-mail válido"'
        ):
            error_text = register_page.get_email_error()
            attach_screenshot(
                driver,
                "O campo de entrada de E-mail exibe o erro de formato valido",
            )
            assert error_text == "Por favor, insira um endereço de e-mail válido"

    # =========================================================================
    # TEST 05 - REGISTRO DE USUÁRIO COM VALIDAÇÃO DE FORÇA DA SENHA
    # =========================================================================
    @allure.story("User Registration - Password Strength Validation")
    @allure.title("test_05_register_weak_password")
    def test_05_register_weak_password(self, driver):
        register_page = RegisterPage(driver)

        with allure.step("1. Navegue até a página de Registro"):
            register_page.open()

        with allure.step("2. Insira um nome de usuário e endereço de e-mail válidos"):
            register_page.enter_username("newuser2")
            register_page.enter_email("newuser2@example.com")

        with allure.step("3. Insira uma senha fraca de 8 caracteres no campo de entrada Senha"):
            register_page.enter_password("12345678")
            register_page.enter_confirm_password("12345678")

        with allure.step("4. Clique no botão Registrar"):
            register_page.click_register()

        with allure.step(
            'Asserção 1: O campo de entrada de Senha exibe o aviso de força '
            '"Pelo menos 8 caracteres, com letras maiúsculas/minúsculas e números"'
        ):
            error_text = register_page.get_password_error()
            attach_screenshot(
                driver,
                "O campo de entrada de Senha exibe o aviso de forca de senha",
            )
            assert (
                error_text
                == "Pelo menos 8 caracteres, com letras maiúsculas/minúsculas e números"
            )

    # =========================================================================
    # TEST 06 - LOGOUT DO USUÁRIO E PROTEÇÃO DA ROTA /DASHBOARD
    # =========================================================================
    @allure.story("User Logout")
    @allure.title("test_06_user_logout")
    def test_06_user_logout(self, driver):
        login_page = LoginPage(driver)
        dashboard_page = DashboardPage(driver)

        with allure.step("1. Faça login como administrador"):
            login_page.login_as_admin()
            dashboard_page.wait_until_loaded()

        with allure.step("2. Clique no menu suspenso de nome de usuário/avatar no canto superior direito"):
            dashboard_page.open_user_dropdown()

        with allure.step("3. Clique no botão Logout no menu suspenso"):
            dashboard_page.click_logout_button()
            login_page.wait_until_loaded()

        with allure.step("Asserção 1: A página redireciona para a página de Login (o caminho da URL é /login)"):
            attach_screenshot(
                driver,
                "A pagina redireciona para a pagina de Login apos logout",
            )
            assert login_page.is_on_login_page()

        with allure.step("4. Acesse diretamente a URL /dashboard"):
            dashboard_page.open_direct()
            login_page.wait_until_loaded()

        with allure.step("Asserção 2: Tentar acessar diretamente a URL do Dashboard redireciona para a página de Login"):
            attach_screenshot(
                driver,
                "Tentar acessar diretamente a URL do Dashboard redireciona para a pagina de Login",
            )
            assert login_page.is_on_login_page()
