# -*- coding: utf-8 -*-
"""
Suíte de Testes Funcionais - Módulo ModelEvaluationFeatures (test/model_evaluation_features.py)
===============================================================================================
Cobre os 2 casos de teste de Avaliação e Comparação de Modelos definidos no
Módulo C1 da prova WSC2026 TP11:
  - test_16_create_evaluation_task   : Criação de tarefa via Wizard em 4 passos
    e acompanhamento real do ciclo de vida (Na fila -> Em execução -> Concluído
    100% -> exibição do botão Ver Resultados).
  - test_17_model_comparison_and_export: Validação de botão desabilitado com
    menos de 2 modelos, comparação de 3 modelos (GPT-5, Claude-4, Gemini-3) e
    exportação simulada em PDF e CSV.
"""

import allure

from pages.login_page import LoginPage
from pages.model_evaluation_page import ModelEvaluationPage
from utils.allure_helper import attach_screenshot
from utils.config import ALLURE_EPIC


@allure.epic(ALLURE_EPIC)
@allure.feature("ModelEvaluationFeatures")
class TestModelEvaluationFeatures:
    """Casos de teste funcionais do módulo de Avaliação de Modelo (Testes 16 e 17)."""

    def _login_and_open_evaluation(self, driver) -> ModelEvaluationPage:
        """Auxiliar interno para autenticar como admin e navegar até Avaliação de Modelo."""
        login_page = LoginPage(driver)
        eval_page = ModelEvaluationPage(driver)

        with allure.step("1. Faça login como administrador"):
            login_page.login_as_admin()

        with allure.step("2. Navegue até a página de Avaliação de Modelo"):
            eval_page.navigate_via_menu()

        return eval_page

    # =========================================================================
    # TEST 16 - CRIAR TAREFA DE AVALIAÇÃO E ACOMPANHAR PROGRESSO
    # =========================================================================
    @allure.story("Model Evaluation - Create Evaluation Task and Track Progress")
    @allure.title("test_16_create_evaluation_task")
    def test_16_create_evaluation_task(self, driver):
        eval_page = self._login_and_open_evaluation(driver)
        previous_count = eval_page.get_evaluation_count()

        with allure.step("3. Clique no botão Criar Avaliação"):
            eval_page.open_create_evaluation_wizard()

        with allure.step("4. Passo 1 - Selecionar Modelos: Marque GPT-5 e Claude-4, clique em Próximo"):
            eval_page.wizard_select_models_and_next(["GPT-5", "Claude-4"])

        with allure.step("5. Passo 2 - Selecionar Conjunto de Dados: Selecione MMLU-Benchmark, clique em Próximo"):
            eval_page.wizard_select_dataset_and_next("MMLU-Benchmark")

        with allure.step(
            "6. Passo 3 - Configurar Dimensões de Avaliação: Marque Precisão, "
            "Velocidade de Resposta, Consumo de Token e defina tempo limite para 60s"
        ):
            eval_page.wizard_configure_dimensions_and_next(
                dimensions=["Precisão", "Velocidade de Resposta", "Consumo de Token"],
                timeout_seconds=60,
            )

        with allure.step("7. Passo 4 - Confirmar: Clique em Enviar"):
            eval_page.wizard_submit()
            eval_id = eval_page.wait_for_new_evaluation_card(previous_count)

        with allure.step("Asserção 1: Status da tarefa quando criada é Na fila"):
            status_queued = eval_page.get_evaluation_status(eval_id)
            attach_screenshot(driver, "Status da tarefa quando criada e Na fila")
            assert status_queued == "Na fila", f"Esperado 'Na fila', obtido '{status_queued}'"

        with allure.step("8. Aguarde a transição de status de Na fila para Em execução"):
            status_running = eval_page.wait_evaluation_running(eval_id)

        with allure.step("Asserção 2: Status da tarefa após o estado Na fila é Em execução"):
            attach_screenshot(driver, "Status da tarefa apos o estado Na fila e Em execucao")
            assert status_running == "Em execução"

        with allure.step("9. Aguarde a barra de progresso atingir 100% e o status mudar para Concluído"):
            status_completed = eval_page.wait_evaluation_completed(eval_id)
            final_progress = eval_page.get_evaluation_progress(eval_id)

        with allure.step("Asserção 3: Status da tarefa após conclusão é Concluído (100%)"):
            attach_screenshot(driver, "Status da tarefa apos conclusao e Concluido")
            assert status_completed == "Concluído"
            assert final_progress == "100%"

        with allure.step("Asserção 4: Após a conclusão, o botão Ver Resultados é exibido abaixo da barra de progresso"):
            btn_visible = eval_page.is_view_results_button_visible(eval_id)
            btn_text = eval_page.get_view_results_button_text(eval_id)
            attach_screenshot(
                driver,
                "Apos a conclusao o botao Ver Resultados e exibido abaixo da barra de progresso",
            )
            assert btn_visible is True
            assert btn_text == "Ver Resultados"

    # =========================================================================
    # TEST 17 - COMPARAÇÃO DE MÚLTIPLOS MODELOS E EXPORTAÇÃO DE RELATÓRIO
    # =========================================================================
    @allure.story("Model Evaluation - Multi-Model Comparison and Report Export")
    @allure.title("test_17_model_comparison_and_export")
    def test_17_model_comparison_and_export(self, driver):
        eval_page = self._login_and_open_evaluation(driver)

        with allure.step("2. Alterne para a aba Comparação de Modelo"):
            eval_page.switch_to_comparison_tab()

        with allure.step("3. Clique no botão Selecionar Modelos e marque inicialmente apenas 1 modelo (GPT-5)"):
            eval_page.open_model_selector()
            enabled_with_zero = eval_page.is_start_comparison_enabled()
            eval_page.select_comparison_model("GPT-5")
            enabled_with_one = eval_page.is_start_comparison_enabled()

        with allure.step("Asserção 1: O botão Iniciar Comparação fica desabilitado quando menos de 2 modelos são selecionados"):
            attach_screenshot(
                driver,
                "O botao Iniciar Comparacao fica desabilitado quando menos de 2 modelos sao selecionados",
            )
            assert enabled_with_zero is False
            assert enabled_with_one is False

        with allure.step("3 (cont.) & 4. Marque Claude-4 e Gemini-3 (total 3 modelos) e clique em Iniciar Comparação"):
            eval_page.select_comparison_model("Claude-4")
            eval_page.select_comparison_model("Gemini-3")
            eval_page.click_start_comparison()

        with allure.step("Asserção 2: A página de resultados da comparação mostra os 3 modelos selecionados"):
            compared_models = eval_page.get_compared_models()
            attach_screenshot(
                driver,
                "A pagina de resultados da comparacao mostra os 3 modelos selecionados",
            )
            assert compared_models == ["GPT-5", "Claude-4", "Gemini-3"]

        with allure.step("5. Clique no botão Exportar PDF"):
            pdf_message = eval_page.click_export_pdf()

        with allure.step('Asserção 3: A mensagem "Exportando relatório PDF (simulado)" é exibida'):
            attach_screenshot(
                driver,
                "A mensagem Exportando relatorio PDF simulado e exibida",
            )
            assert pdf_message == "Exportando relatório PDF (simulado)"

        with allure.step("6. Clique no botão Exportar CSV"):
            csv_message = eval_page.click_export_csv()

        with allure.step('Asserção 4: A mensagem "Exportando relatório CSV (simulado)" é exibida'):
            attach_screenshot(
                driver,
                "A mensagem Exportando relatorio CSV simulado e exibida",
            )
            assert csv_message == "Exportando relatório CSV (simulado)"
