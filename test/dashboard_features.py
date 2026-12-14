# -*- coding: utf-8 -*-
"""
Suíte de Testes Funcionais - Módulo DashboardFeatures (test/dashboard_features.py)
==================================================================================
Cobre o caso de teste de exibição de dados do painel de Estatísticas de Uso
definido no Módulo C1 da prova WSC2026 TP11:
  - test_15_dashboard_data_display: Validação dos 4 cartões de visão geral,
    valores não vazios, visibilidade dos gráficos de Tendência e Distribuição
    de Tipo de Serviço (pizza) e contagem >= 40 registros em Detalhes de Chamada.
"""

import allure

from pages.login_page import LoginPage
from pages.usage_statistics_page import UsageStatisticsPage
from utils.allure_helper import attach_screenshot
from utils.config import ALLURE_EPIC


@allure.epic(ALLURE_EPIC)
@allure.feature("DashboardFeatures")
class TestDashboardFeatures:
    """Casos de teste funcionais do módulo de Estatísticas de Uso / Painel (Teste 15)."""

    # =========================================================================
    # TEST 15 - EXIBIÇÃO DE DADOS DO PAINEL DE ESTATÍSTICAS DE USO
    # =========================================================================
    @allure.story("Usage Statistics - Dashboard Data Display")
    @allure.title("test_15_dashboard_data_display")
    def test_15_dashboard_data_display(self, driver):
        login_page = LoginPage(driver)
        usage_page = UsageStatisticsPage(driver)

        with allure.step("1. Faça login como administrador"):
            login_page.login_as_admin()

        with allure.step("2. Navegue até a página de Estatísticas de Uso"):
            usage_page.navigate_via_menu()

        expected_cards = [
            "Total de Chamadas de API",
            "Servidores Ativos",
            "Tokens Ativos",
            "Custo Mensal",
        ]
        cards = usage_page.get_overview_cards()

        with allure.step(
            "Asserção 1: Quatro cartões de visão geral são exibidos na parte superior: "
            "Total de Chamadas de API, Servidores Ativos, Tokens Ativos, Custo Mensal"
        ):
            attach_screenshot(
                driver,
                "Quatro cartoes de visao geral sao exibidos na parte superior",
            )
            assert len(cards) == 4, f"Esperados 4 cartões, encontrados {len(cards)}: {cards}"
            for title in expected_cards:
                assert title in cards, f"Cartão '{title}' não encontrado. Obtidos: {list(cards.keys())}"

        with allure.step("Asserção 2: Os valores de cada cartão não estão vazios"):
            attach_screenshot(driver, "Os valores de cada cartao nao estao vazios")
            for title, value in cards.items():
                assert value != "", f"Valor do cartão '{title}' está vazio."

        with allure.step("Asserção 3: O gráfico de Tendência de Chamadas de API está visível"):
            trend_visible = usage_page.is_api_trend_chart_visible()
            attach_screenshot(
                driver,
                "O grafico de Tendencia de Chamadas de API esta visivel",
            )
            assert trend_visible is True

        with allure.step("Asserção 4: O gráfico de pizza de Distribuição de Tipo de Serviço está visível"):
            pie_visible = usage_page.is_service_type_pie_chart_visible()
            attach_screenshot(
                driver,
                "O grafico de pizza de Distribuicao de Tipo de Servico esta visivel",
            )
            assert pie_visible is True

        with allure.step("Asserção 5: A contagem de registros de Detalhes de Chamada é >= 40 registros"):
            record_count = usage_page.get_call_details_record_count()
            attach_screenshot(
                driver,
                "A contagem de registros de Detalhes de Chamada e maior ou igual a 40",
            )
            assert record_count >= 40, f"Esperado >= 40 registros, encontrado {record_count}"
