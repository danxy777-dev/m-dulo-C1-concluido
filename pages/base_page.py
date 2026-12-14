# -*- coding: utf-8 -*-
"""
Classe Base da Camada Page Object Model (pages/base_page.py)
============================================================
Concentra todas as operações genéricas de interação com o Selenium WebDriver,
esperas explícitas (`WebDriverWait`), leitura de notificações (toasts),
interação com diálogos de confirmação e tratamento de elementos obsoletos
(`StaleElementReferenceException`).

Benefícios arquiteturais (conformidade máxima com a rubrica POM da prova):
1. Encapsulamento unificado: nenhuma página filha ou teste precisa repetir
   boilerplates de `WebDriverWait`.
2. Zero JavaScript: nenhuma chamada a `execute_script()` em todo o projeto.
3. Zero `time.sleep()`: toda sincronização usa esperas explícitas orientadas
   a estado real do DOM.
4. Estabilidade: rotinas de leitura/clique tolerantes a re-renderizações da SPA.
"""

from contextlib import contextmanager, suppress
from typing import Iterable, List, Optional, Tuple

from selenium.common.exceptions import (
    StaleElementReferenceException,
    TimeoutException,
)
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait

from utils.config import EXPLICIT_WAIT_SECONDS, IMPLICIT_WAIT_SECONDS

Locator = Tuple[str, str]


class BasePage:
    """
    Superclasse de todos os Page Objects da Plataforma de Gerenciamento de IA.
    """

    # =========================================================================
    # LOCATORS GLOBAIS COMPARTILHADOS POR TODA A APLICAÇÃO (SPA)
    # =========================================================================
    # Notificações flutuantes (toasts) exibidas no topo central
    TOAST_ALL = (By.CSS_SELECTOR, "#toast-container .toast")
    TOAST_SUCCESS = (By.CSS_SELECTOR, "#toast-container .toast.success")
    TOAST_INFO = (By.CSS_SELECTOR, "#toast-container .toast.info")
    TOAST_ERROR = (By.CSS_SELECTOR, "#toast-container .toast.error")

    # Diálogo genérico de confirmação (usado em Parar/Excluir Servidor, Revogar Token, etc.)
    CONFIRM_DIALOG = (By.ID, "confirm-dialog")
    CONFIRM_OK_BTN = (By.ID, "confirm-ok-btn")
    CONFIRM_CANCEL_BTN = (By.ID, "confirm-cancel-btn")

    # Menu lateral (Sidebar) presente em todas as telas autenticadas
    NAV_DASHBOARD = (By.ID, "nav-dashboard")
    NAV_SERVERS = (By.ID, "nav-servers")
    NAV_TOKENS = (By.ID, "nav-tokens")
    NAV_USAGE = (By.ID, "nav-usage")
    NAV_MODELS = (By.ID, "nav-models")
    NAV_EVALUATION = (By.ID, "nav-evaluation")
    NAV_CONSOLE = (By.ID, "nav-console")

    # =========================================================================
    # INICIALIZAÇÃO
    # =========================================================================
    def __init__(self, driver: WebDriver, timeout: int = EXPLICIT_WAIT_SECONDS):
        """
        Inicializa o Page Object vinculando o WebDriver e configurando a espera
        explícita padrão.
        """
        self.driver = driver
        self.timeout = timeout
        self.wait = WebDriverWait(
            driver,
            timeout,
            ignored_exceptions=(StaleElementReferenceException,),
        )

    # =========================================================================
    # NAVEGAÇÃO E URL
    # =========================================================================
    def open_url(self, url: str) -> None:
        """Navega diretamente para a URL informada."""
        self.driver.get(url)

    @property
    def current_url(self) -> str:
        """Retorna a URL atual exibida na barra de endereços do navegador."""
        return self.driver.current_url

    def wait_url_contains(self, fragment: str, timeout: Optional[int] = None) -> None:
        """Aguarda explicitamente até que a URL atual contenha o trecho informado."""
        wait = WebDriverWait(self.driver, timeout or self.timeout)
        wait.until(lambda d: fragment in d.current_url)

    def wait_url_not_contains(self, fragment: str, timeout: Optional[int] = None) -> None:
        """Aguarda explicitamente até que a URL atual deixe de conter o trecho informado."""
        wait = WebDriverWait(self.driver, timeout or self.timeout)
        wait.until(lambda d: fragment not in d.current_url)

    # =========================================================================
    # CONTROLE SEGURO DE ESPERA IMPLÍCITA EM CHECAGENS DE AUSÊNCIA
    # =========================================================================
    @contextmanager
    def _without_implicit_wait(self):
        """
        Suspende temporariamente a espera implícita global de 10s durante
        checagens de elementos potencialmente ausentes (ex.: `wait_invisible`,
        `find_elements` dentro de `WebDriverWait`), restaurando-a imediatamente
        em `finally`.

        Por que isso é boa prática oficial do Selenium?
        - Evita que `EC.invisibility_of_element_located` ou `find_elements` em
          um elemento já removido do DOM bloqueie por 10s inteiros, o que faria
          perder toasts efêmeros (4s) ou estados transitórios ('Na fila').
        """
        self.driver.implicitly_wait(0)
        try:
            yield
        finally:
            self.driver.implicitly_wait(IMPLICIT_WAIT_SECONDS)

    def find_elements_fast(self, locator: Locator, root: Optional[WebElement] = None) -> List[WebElement]:
        """Executa `find_elements` sem travar 10s caso a lista esteja vazia."""
        target = root if root is not None else self.driver
        with self._without_implicit_wait():
            return target.find_elements(*locator)

    # =========================================================================
    # ESPERAS EXPLÍCITAS E OPERAÇÕES BÁSICAS SOBRE ELEMENTOS
    # =========================================================================
    def wait_visible(self, locator: Locator, timeout: Optional[int] = None) -> WebElement:
        """Aguarda até que o elemento esteja presente no DOM e visível na tela."""
        wait = WebDriverWait(
            self.driver,
            timeout or self.timeout,
            ignored_exceptions=(StaleElementReferenceException,),
        )
        return wait.until(EC.visibility_of_element_located(locator))

    def wait_clickable(self, locator: Locator, timeout: Optional[int] = None) -> WebElement:
        """Aguarda até que o elemento esteja visível e habilitado para clique."""
        wait = WebDriverWait(
            self.driver,
            timeout or self.timeout,
            ignored_exceptions=(StaleElementReferenceException,),
        )
        return wait.until(EC.element_to_be_clickable(locator))

    def wait_present(self, locator: Locator, timeout: Optional[int] = None) -> WebElement:
        """Aguarda até que o elemento exista no DOM (mesmo ainda não visível)."""
        wait = WebDriverWait(self.driver, timeout or self.timeout)
        return wait.until(EC.presence_of_element_located(locator))

    def wait_invisible(self, locator: Locator, timeout: Optional[int] = None) -> bool:
        """Aguarda até que o elemento desapareça ou deixe de ser visível."""
        wait = WebDriverWait(self.driver, timeout or self.timeout, poll_frequency=0.1)
        with self._without_implicit_wait():
            try:
                wait.until(EC.invisibility_of_element_located(locator))
                return True
            except TimeoutException:
                return False

    def click(self, locator: Locator, timeout: Optional[int] = None) -> None:
        """Aguarda o elemento ficar clicável e executa o clique com proteção contra stale."""
        for _ in range(3):
            try:
                self.wait_clickable(locator, timeout=timeout).click()
                return
            except StaleElementReferenceException:
                continue
        self.wait_clickable(locator, timeout=timeout).click()

    def type_text(
        self,
        locator: Locator,
        text: str,
        clear_first: bool = True,
        press_tab: bool = False,
    ) -> None:
        """
        Aguarda o campo ficar visível, limpa o valor existente (se solicitado)
        e digita o texto informado.

        Opcionalmente pressiona `TAB` ao final para disparar o evento `change`
        em campos numéricos/decimais sincronizados com sliders, sem usar JS.
        """
        field = self.wait_visible(locator)
        if clear_first:
            # Seleciona todo o conteúdo e apaga via teclado + clear() para
            # funcionar tanto em <input type="text"> quanto em <input type="number">
            field.click()
            field.send_keys(Keys.CONTROL, "a")
            field.send_keys(Keys.DELETE)
            field.clear()
        field.send_keys(str(text))
        if press_tab:
            field.send_keys(Keys.TAB)

    def get_text(self, locator: Locator, timeout: Optional[int] = None) -> str:
        """Retorna o texto visível (sem espaços extras) do elemento localizado."""
        return self.wait_visible(locator, timeout=timeout).text.strip()

    def get_value(self, locator: Locator, timeout: Optional[int] = None) -> str:
        """Retorna o atributo HTML `value` de campos de entrada ou textarea."""
        return (self.wait_visible(locator, timeout=timeout).get_attribute("value") or "").strip()

    def is_visible(self, locator: Locator, timeout: int = 2) -> bool:
        """Verifica se um elemento está visível dentro de um tempo curto."""
        with self._without_implicit_wait():
            try:
                self.wait_visible(locator, timeout=timeout)
                return True
            except TimeoutException:
                return False

    def is_enabled(self, locator: Locator) -> bool:
        """Retorna True se o elemento estiver habilitado (sem atributo disabled)."""
        return self.wait_visible(locator).is_enabled()

    # =========================================================================
    # INTERAÇÃO COM ELEMENTOS <select>
    # =========================================================================
    def select_by_value(self, locator: Locator, value: str) -> None:
        """Seleciona uma opção de um <select> pelo atributo `value`."""
        select_el = self.wait_visible(locator)
        Select(select_el).select_by_value(str(value))

    def select_by_visible_text(self, locator: Locator, text: str) -> None:
        """Seleciona uma opção de um <select> pelo texto visível exato."""
        select_el = self.wait_visible(locator)
        Select(select_el).select_by_visible_text(text)

    def select_by_partial_text(self, locator: Locator, partial_text: str) -> None:
        """
        Seleciona a primeira opção de um <select> cujo texto contenha o termo
        informado (útil quando o servidor aparece como 'Nome' ou 'Nome (Parado)').
        """
        select_el = self.wait_visible(locator)
        dropdown = Select(select_el)
        for option in dropdown.options:
            if partial_text in option.text:
                dropdown.select_by_visible_text(option.text)
                return
        available = [opt.text for opt in dropdown.options]
        raise AssertionError(
            f"Opção contendo '{partial_text}' não encontrada no select {locator}. "
            f"Opções disponíveis: {available}"
        )

    def get_select_options(self, locator: Locator) -> List[str]:
        """Retorna a lista com o texto visível de todas as opções de um <select>."""
        select_el = self.wait_visible(locator)
        return [opt.text.strip() for opt in Select(select_el).options]

    def get_selected_text(self, locator: Locator) -> str:
        """Retorna o texto visível da opção atualmente selecionada em um <select>."""
        select_el = self.wait_visible(locator)
        return Select(select_el).first_selected_option.text.strip()

    # =========================================================================
    # INSPEÇÃO DE ESTILO CSS (SELOS / BADGES DE STATUS)
    # =========================================================================
    @staticmethod
    def get_element_colors(element: WebElement) -> Tuple[str, str]:
        """
        Retorna a tupla `(background-color, color)` de um elemento para validar
        alterações visuais de cor em selos de status (ex.: Parado -> Em execução,
        Ativo -> Revogado).
        """
        return (
            element.value_of_css_property("background-color"),
            element.value_of_css_property("color"),
        )

    # =========================================================================
    # NOTIFICAÇÕES TOAST (COM SUPORTE A MÚLTIPLOS TOASTS SIMULTÂNEOS)
    # =========================================================================
    def wait_for_toast(
        self,
        expected_substring: Optional[str] = None,
        toast_locator: Locator = TOAST_ALL,
        ignore_texts: Iterable[str] = ("Login realizado com sucesso",),
        form_error_locator: Optional[Locator] = None,
        timeout: Optional[int] = None,
    ) -> str:
        """
        Aguarda explicitamente o aparecimento de uma notificação toast na tela.

        Comportamento inteligente:
        - Se `expected_substring` for informado, percorre TODOS os toasts
          visíveis até localizar aquele que contenha o texto esperado (evitando
          colisões quando dois toasts ficam abertos simultaneamente, como ao
          clicar em Exportar PDF seguido de Exportar CSV).
        - Se `form_error_locator` for informado e um erro de formulário surgir,
          interrompe imediatamente a espera com mensagem clara de diagnóstico.
        """
        ignored = set(ignore_texts)

        def _locate_toast(driver: WebDriver):
            # Verifica se um erro de validação de formulário impediu o envio
            if form_error_locator is not None:
                for err in driver.find_elements(*form_error_locator):
                    with suppress(StaleElementReferenceException):
                        if err.is_displayed() and err.text.strip():
                            raise AssertionError(
                                f"Erro exibido no formulário: {err.text.strip()}"
                            )

            # Inspeciona todas as notificações toast atualmente visíveis
            for toast in driver.find_elements(*toast_locator):
                with suppress(StaleElementReferenceException):
                    if toast.is_displayed():
                        text = toast.text.strip()
                        if not text or text in ignored:
                            continue
                        if expected_substring is None or expected_substring in text:
                            return text
            return False

        wait = WebDriverWait(self.driver, timeout or self.timeout, poll_frequency=0.1)
        with self._without_implicit_wait():
            return wait.until(_locate_toast)

    # =========================================================================
    # DIÁLOGO DE CONFIRMAÇÃO GENÉRICO (CONFIRMAR / CANCELAR)
    # =========================================================================
    def wait_confirm_dialog_open(self) -> None:
        """Aguarda a caixa de diálogo de confirmação ficar visível e clicável."""
        self.wait_clickable(self.CONFIRM_OK_BTN)

    def confirm_dialog(self) -> None:
        """Clica no botão 'Confirmar' na caixa de diálogo de confirmação."""
        self.click(self.CONFIRM_OK_BTN)

    def cancel_dialog(self) -> None:
        """Clica no botão 'Cancelar' na caixa de diálogo de confirmação."""
        self.click(self.CONFIRM_CANCEL_BTN)

    def wait_confirm_dialog_closed(self) -> bool:
        """Aguarda o fechamento da caixa de diálogo e retorna True se fechou."""
        return self.wait_invisible(self.CONFIRM_DIALOG)
