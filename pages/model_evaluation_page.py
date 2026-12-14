# -*- coding: utf-8 -*-
"""
Page Object de Avaliação de Modelo (pages/model_evaluation_page.py)
===================================================================
Encapsula todos os seletores (locators) e ações da tela `/evaluation`, dividida
em duas abas principais:
1. **Tarefas de Avaliação**:
   - Assistente (Wizard) de 4 passos para criar uma tarefa de avaliação:
     Passo 1 (Modelos) -> Passo 2 (Conjunto de Dados) -> Passo 3 (Dimensões e
     Tempo Limite) -> Passo 4 (Confirmar/Enviar).
   - Monitoramento em tempo real da transição de status da tarefa
     (`Na fila` -> `Em execução` -> `Concluído`), progresso (0% -> 100%) e
     exibição do botão 'Ver Resultados'.
2. **Comparação de Modelo**:
   - Seleção de múltiplos modelos, validação de estado desabilitado do botão
     'Iniciar Comparação' quando há menos de 2 modelos selecionados, exibição
     dos resultados comparativos e exportação simulada em PDF e CSV.

Casos de teste atendidos:
- `test_16_create_evaluation_task`
- `test_17_model_comparison_and_export`
"""

from contextlib import suppress
from typing import Iterable, List, Optional

from selenium.common.exceptions import StaleElementReferenceException
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support.ui import WebDriverWait

from pages.base_page import BasePage
from utils.config import (
    EVALUATION_COMPLETION_TIMEOUT,
    EVALUATION_QUEUE_TO_RUNNING_TIMEOUT,
    EVALUATION_URL,
)


class ModelEvaluationPage(BasePage):
    """Page Object da página de Avaliação de Modelo (`/evaluation`)."""

    # =========================================================================
    # URL E LOCATORS (SELETORES DE AVALIAÇÃO E COMPARAÇÃO DE MODELOS)
    # =========================================================================
    URL = EVALUATION_URL

    # Abas principais da página
    TAB_TASKS = (By.ID, "tab-tasks")
    TAB_COMPARISON = (By.ID, "tab-comparison")
    TAB_PANEL_TASKS = (By.ID, "tab-panel-tasks")
    TAB_PANEL_COMPARISON = (By.ID, "tab-panel-comparison")

    # Aba 1: Lista de tarefas de avaliação e elementos internos de cada cartão
    CREATE_EVALUATION_BTN = (By.ID, "create-evaluation-btn")
    EVALUATION_LIST = (By.ID, "evaluation-list")
    EVALUATION_CARDS = (By.CSS_SELECTOR, "#evaluation-list .evaluation-card")
    FIRST_EVALUATION_CARD = (By.CSS_SELECTOR, "#evaluation-list .evaluation-card:first-child")
    CARD_STATUS_BADGE = (By.CSS_SELECTOR, ".eval-status")
    CARD_PROGRESS_TEXT = (By.CSS_SELECTOR, ".progress-text")
    CARD_VIEW_RESULTS_BTN = (By.CSS_SELECTOR, ".btn-view-results")

    # Assistente (Wizard) de criação de avaliação (#evaluation-wizard)
    WIZARD_MODAL = (By.ID, "evaluation-wizard")
    WIZARD_ERROR = (By.ID, "wizard-error")
    WIZARD_TIMEOUT_INPUT = (By.ID, "eval-timeout")
    WIZARD_PREV_BTN = (By.ID, "wizard-prev")
    WIZARD_NEXT_BTN = (By.ID, "wizard-next")
    WIZARD_SUBMIT_BTN = (By.ID, "wizard-submit")
    WIZARD_CANCEL_BTN = (By.ID, "wizard-cancel")

    # Aba 2: Comparação de Modelos e Exportação
    SELECT_MODELS_BTN = (By.ID, "select-models-btn")
    MODEL_SELECTOR_PANEL = (By.ID, "model-selector")
    START_COMPARISON_BTN = (By.ID, "start-comparison-btn")
    COMPARISON_RESULT_PAGE = (By.ID, "comparison-result-page")
    COMPARISON_MODEL_HEADERS = (By.CSS_SELECTOR, "#comparison-table th.comparison-model")
    EXPORT_PDF_BTN = (By.ID, "export-pdf-btn")
    EXPORT_CSV_BTN = (By.ID, "export-csv-btn")

    # =========================================================================
    # NAVEGAÇÃO ENTRE PÁGINA E ABAS
    # =========================================================================
    def navigate_via_menu(self) -> None:
        """Clica em 'Avaliação de Modelo' na sidebar e aguarda a página carregar."""
        self.click(self.NAV_EVALUATION)
        self.wait_url_contains("/evaluation")
        self.wait_visible(self.CREATE_EVALUATION_BTN)

    def switch_to_comparison_tab(self) -> None:
        """Alterna para a aba 'Comparação de Modelo'."""
        self.click(self.TAB_COMPARISON)
        self.wait_visible(self.SELECT_MODELS_BTN)

    def switch_to_tasks_tab(self) -> None:
        """Alterna para a aba 'Tarefas de Avaliação'."""
        self.click(self.TAB_TASKS)
        self.wait_visible(self.CREATE_EVALUATION_BTN)

    # =========================================================================
    # ABA 1: ASSISTENTE DE CRIAÇÃO DE TAREFA DE AVALIAÇÃO (4 PASSOS)
    # =========================================================================
    def open_create_evaluation_wizard(self) -> None:
        """Clica no botão '+ Criar Avaliação' e aguarda o Passo 1 do assistente."""
        self.click(self.CREATE_EVALUATION_BTN)
        self.wait_visible(self.WIZARD_MODAL)

    def wizard_select_models_and_next(self, models: Iterable[str]) -> None:
        """Passo 1 do Wizard: marca os modelos desejados e avança para o Passo 2."""
        for model_name in models:
            locator = (By.CSS_SELECTOR, f'input[name="eval-model"][value="{model_name}"]')
            cb = self.wait_clickable(locator)
            if not cb.is_selected():
                cb.click()
        self.click(self.WIZARD_NEXT_BTN)

    def wizard_select_dataset_and_next(self, dataset_name: str) -> None:
        """Passo 2 do Wizard: seleciona o conjunto de dados (radio) e avança para o Passo 3."""
        locator = (By.CSS_SELECTOR, f'input[name="eval-dataset"][value="{dataset_name}"]')
        radio = self.wait_clickable(locator)
        if not radio.is_selected():
            radio.click()
        self.click(self.WIZARD_NEXT_BTN)

    def wizard_configure_dimensions_and_next(
        self, dimensions: Iterable[str], timeout_seconds: int
    ) -> None:
        """
        Passo 3 do Wizard: marca as dimensões de avaliação, define o tempo
        limite em segundos e avança para o Passo 4 (Resumo/Confirmação).
        """
        for dimension in dimensions:
            locator = (By.CSS_SELECTOR, f'input[name="eval-dimension"][value="{dimension}"]')
            cb = self.wait_clickable(locator)
            if not cb.is_selected():
                cb.click()
        self.type_text(self.WIZARD_TIMEOUT_INPUT, str(timeout_seconds))
        self.click(self.WIZARD_NEXT_BTN)
        self.wait_visible(self.WIZARD_SUBMIT_BTN)

    def wizard_submit(self) -> None:
        """Passo 4 do Wizard: clica em 'Enviar' e aguarda o modal fechar."""
        self.click(self.WIZARD_SUBMIT_BTN)
        self.wait_invisible(self.WIZARD_MODAL)

    # =========================================================================
    # ABA 1: ACOMPANHAMENTO DE PROGRESSO E STATUS DA TAREFA
    # =========================================================================
    def get_evaluation_count(self) -> int:
        """Retorna a quantidade de cartões de avaliação atualmente na lista."""
        return len(self.find_elements_fast(self.EVALUATION_CARDS))

    def wait_for_new_evaluation_card(self, previous_count: int) -> str:
        """
        Aguarda explicitamente o novo cartão de avaliação surgir no topo da
        lista e retorna seu `data-eval-id`.
        """
        self.wait.until(lambda d: self.get_evaluation_count() > previous_count)
        card = self.wait_visible(self.FIRST_EVALUATION_CARD)
        return card.get_attribute("data-eval-id")

    @staticmethod
    def _card_locator(eval_id: str):
        return (By.CSS_SELECTOR, f'.evaluation-card[data-eval-id="{eval_id}"]')

    def _get_card(self, eval_id: str) -> WebElement:
        return self.wait_visible(self._card_locator(eval_id))

    def get_evaluation_status(self, eval_id: str) -> str:
        """Retorna o texto do selo de status da tarefa ('Na fila', 'Em execução', 'Concluído')."""
        for _ in range(3):
            with suppress(StaleElementReferenceException):
                card = self._get_card(eval_id)
                return card.find_element(*self.CARD_STATUS_BADGE).text.strip()
        card = self._get_card(eval_id)
        return card.find_element(*self.CARD_STATUS_BADGE).text.strip()

    def get_evaluation_progress(self, eval_id: str) -> str:
        """Retorna o texto percentual da barra de progresso (ex.: '0%', '54%', '100%')."""
        for _ in range(3):
            with suppress(StaleElementReferenceException):
                card = self._get_card(eval_id)
                return card.find_element(*self.CARD_PROGRESS_TEXT).text.strip()
        card = self._get_card(eval_id)
        return card.find_element(*self.CARD_PROGRESS_TEXT).text.strip()

    def wait_evaluation_status(
        self, eval_id: str, expected_status: str, timeout: int
    ) -> str:
        """Aguarda explicitamente a tarefa atingir o status `expected_status`."""
        wait = WebDriverWait(
            self.driver,
            timeout,
            poll_frequency=0.25,
            ignored_exceptions=(StaleElementReferenceException,),
        )
        wait.until(lambda d: self.get_evaluation_status(eval_id) == expected_status)
        return self.get_evaluation_status(eval_id)

    def wait_evaluation_running(self, eval_id: str) -> str:
        """Aguarda a transição 'Na fila' -> 'Em execução'."""
        return self.wait_evaluation_status(
            eval_id, "Em execução", timeout=EVALUATION_QUEUE_TO_RUNNING_TIMEOUT
        )

    def wait_evaluation_completed(self, eval_id: str) -> str:
        """Aguarda a transição para 'Concluído' e a barra de progresso em 100%."""
        wait = WebDriverWait(
            self.driver,
            EVALUATION_COMPLETION_TIMEOUT,
            poll_frequency=0.3,
            ignored_exceptions=(StaleElementReferenceException,),
        )
        wait.until(
            lambda d: self.get_evaluation_status(eval_id) == "Concluído"
            and self.get_evaluation_progress(eval_id) == "100%"
        )
        return self.get_evaluation_status(eval_id)

    def is_view_results_button_visible(self, eval_id: str) -> bool:
        """Verifica se o botão 'Ver Resultados' está visível abaixo da barra de progresso."""
        locator = (
            By.CSS_SELECTOR,
            f'.evaluation-card[data-eval-id="{eval_id}"] .btn-view-results',
        )
        return self.is_visible(locator, timeout=5)

    def get_view_results_button_text(self, eval_id: str) -> str:
        """Retorna o texto do botão 'Ver Resultados' da tarefa concluída."""
        locator = (
            By.CSS_SELECTOR,
            f'.evaluation-card[data-eval-id="{eval_id}"] .btn-view-results',
        )
        return self.get_text(locator)

    # =========================================================================
    # ABA 2: COMPARAÇÃO DE MÚLTIPLOS MODELOS E EXPORTAÇÃO DE RELATÓRIO
    # =========================================================================
    def open_model_selector(self) -> None:
        """Clica em 'Selecionar Modelos' para expandir o painel de checkboxes."""
        self.click(self.SELECT_MODELS_BTN)
        self.wait_visible(self.MODEL_SELECTOR_PANEL)

    def select_comparison_model(self, model_name: str) -> None:
        """Marca o checkbox de um modelo no seletor de comparação."""
        locator = (By.CSS_SELECTOR, f'input[name="compare-model"][value="{model_name}"]')
        cb = self.wait_clickable(locator)
        if not cb.is_selected():
            cb.click()

    def is_start_comparison_enabled(self) -> bool:
        """Retorna True se o botão 'Iniciar Comparação' estiver habilitado."""
        return self.is_enabled(self.START_COMPARISON_BTN)

    def click_start_comparison(self) -> None:
        """Clica em 'Iniciar Comparação' e aguarda a renderização da tabela de resultados."""
        self.click(self.START_COMPARISON_BTN)
        self.wait_visible(self.COMPARISON_RESULT_PAGE)

    def get_compared_models(self) -> List[str]:
        """Retorna a lista de nomes de modelos exibidos na tabela de comparação."""
        self.wait_visible(self.COMPARISON_RESULT_PAGE)
        headers = self.driver.find_elements(*self.COMPARISON_MODEL_HEADERS)
        return [h.text.strip() for h in headers if h.is_displayed()]

    def click_export_pdf(self) -> str:
        """Clica em 'Exportar PDF' e retorna o texto da notificação exibida."""
        self.click(self.EXPORT_PDF_BTN)
        return self.wait_for_toast(
            expected_substring="Exportando relatório PDF (simulado)",
            toast_locator=self.TOAST_INFO,
        )

    def click_export_csv(self) -> str:
        """Clica em 'Exportar CSV' e retorna o texto da notificação exibida."""
        self.click(self.EXPORT_CSV_BTN)
        return self.wait_for_toast(
            expected_substring="Exportando relatório CSV (simulado)",
            toast_locator=self.TOAST_INFO,
        )
