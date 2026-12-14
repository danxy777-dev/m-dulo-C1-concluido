# -*- coding: utf-8 -*-
"""
Page Object de Estatísticas de Uso (pages/usage_statistics_page.py)
===================================================================
Encapsula todos os seletores (locators) e leituras da tela `/usage`:
- Os 4 cartões de visão geral no topo (Total de Chamadas de API, Servidores
  Ativos, Tokens Ativos e Custo Mensal).
- Os dois gráficos SVG (Tendência de Chamadas de API e Distribuição de Tipo de
  Serviço).
- A tabela de Detalhes de Chamada e sua contagem total de registros.

Caso de teste atendido:
- `test_15_dashboard_data_display` (Módulo `DashboardFeatures`)
"""

from typing import Dict

from selenium.webdriver.common.by import By

from pages.base_page import BasePage
from utils.config import USAGE_URL


class UsageStatisticsPage(BasePage):
    """Page Object da página de Estatísticas de Uso (`/usage`)."""

    # =========================================================================
    # URL E LOCATORS (SELETORES DE ESTATÍSTICAS DE USO)
    # =========================================================================
    URL = USAGE_URL

    # Cartões de visão geral no topo da página
    USAGE_CARDS_CONTAINER = (By.ID, "usage-cards")
    OVERVIEW_CARDS = (By.CSS_SELECTOR, "#usage-cards .overview-card")
    CARD_TITLE = (By.CSS_SELECTOR, ".card-title")
    CARD_VALUE = (By.CSS_SELECTOR, ".card-value")

    CARD_TOTAL_CALLS = (By.ID, "card-total-calls")
    CARD_ACTIVE_SERVERS = (By.ID, "card-active-servers")
    CARD_ACTIVE_TOKENS = (By.ID, "card-active-tokens")
    CARD_MONTHLY_COST = (By.ID, "card-monthly-cost")

    # Gráficos de tendência (linha) e distribuição de serviço (pizza)
    API_TREND_CHART_BOX = (By.ID, "api-trend-chart")
    API_TREND_CHART_SVG = (By.CSS_SELECTOR, "#api-trend-chart svg")
    SERVICE_TYPE_CHART_BOX = (By.ID, "service-type-chart")
    SERVICE_TYPE_CHART_SVG = (By.CSS_SELECTOR, "#service-type-chart svg")

    # Tabela de Detalhes de Chamada
    CALL_DETAILS_COUNT = (By.ID, "call-details-count")
    CALL_DETAILS_TABLE = (By.ID, "call-details-table")
    CALL_DETAIL_ROWS = (By.CSS_SELECTOR, "#call-details-table tbody tr.call-detail-row")

    # =========================================================================
    # NAVEGAÇÃO
    # =========================================================================
    def navigate_via_menu(self) -> None:
        """Clica em 'Estatísticas de Uso' na sidebar e aguarda os dados carregarem."""
        self.click(self.NAV_USAGE)
        self.wait_url_contains("/usage")
        self.wait_visible(self.USAGE_CARDS_CONTAINER)
        self.wait_visible(self.CALL_DETAILS_TABLE)

    # =========================================================================
    # LEITURA DOS CARTÕES DE VISÃO GERAL
    # =========================================================================
    def get_overview_cards(self) -> Dict[str, str]:
        """
        Lê todos os cartões de visão geral exibidos no topo da página e retorna
        um dicionário `{título_do_cartão: valor_exibido}`.

        Exemplo de retorno:
        {
            "Total de Chamadas de API": "214.560",
            "Servidores Ativos": "5",
            "Tokens Ativos": "5",
            "Custo Mensal": "US$ 1.234,56"
        }
        """
        self.wait_visible(self.USAGE_CARDS_CONTAINER)
        cards = self.driver.find_elements(*self.OVERVIEW_CARDS)
        result: Dict[str, str] = {}
        for card in cards:
            if card.is_displayed():
                title = card.find_element(*self.CARD_TITLE).text.strip()
                value = card.find_element(*self.CARD_VALUE).text.strip()
                result[title] = value
        return result

    # =========================================================================
    # VERIFICAÇÃO DE VISIBILIDADE DOS GRÁFICOS
    # =========================================================================
    def is_api_trend_chart_visible(self) -> bool:
        """Retorna True se o gráfico SVG de Tendência de Chamadas de API estiver visível."""
        return self.wait_visible(self.API_TREND_CHART_SVG).is_displayed()

    def is_service_type_pie_chart_visible(self) -> bool:
        """Retorna True se o gráfico de pizza SVG de Distribuição de Tipo de Serviço estiver visível."""
        return self.wait_visible(self.SERVICE_TYPE_CHART_SVG).is_displayed()

    # =========================================================================
    # LEITURA DA TABELA DE DETALHES DE CHAMADA
    # =========================================================================
    def get_call_details_record_count(self) -> int:
        """Retorna o número total de linhas exibidas na tabela Detalhes de Chamada."""
        self.wait_visible(self.CALL_DETAILS_TABLE)
        return len(self.driver.find_elements(*self.CALL_DETAIL_ROWS))
