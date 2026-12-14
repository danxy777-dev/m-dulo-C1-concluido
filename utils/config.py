# -*- coding: utf-8 -*-
"""
Módulo de Configurações Globais (utils/config.py)
=================================================
Centraliza todas as constantes de ambiente, URLs, credenciais, tempos de espera
e metadados do relatório Allure.

Objetivo arquitetural:
- Evitar URLs ou credenciais espalhadas ("hardcoded") em múltiplos Page Objects
  ou casos de teste.
- Facilitar a troca do ambiente de SIMULAÇÃO (http://localhost:8300) para o
  ambiente OFICIAL DA PROVA (http://192.168.20.130:8300) alterando apenas uma
  variável de ambiente (AMP_BASE_URL) ou a constante DEFAULT_BASE_URL abaixo.
"""

import os

# ---------------------------------------------------------------------------
# URL Base da Aplicação Alvo
# ---------------------------------------------------------------------------
# No simulador local do kit de treino: http://localhost:8300
# No dia da prova oficial WSC2026:    http://192.168.20.130:8300
DEFAULT_BASE_URL = "http://localhost:8300"
BASE_URL = os.environ.get("AMP_BASE_URL", DEFAULT_BASE_URL).rstrip("/")

# Rotas principais da SPA (Single Page Application)
LOGIN_URL = f"{BASE_URL}/login"
REGISTER_URL = f"{BASE_URL}/register"
DASHBOARD_URL = f"{BASE_URL}/dashboard"
SERVERS_URL = f"{BASE_URL}/servers"
TOKENS_URL = f"{BASE_URL}/tokens"
USAGE_URL = f"{BASE_URL}/usage"
MODELS_URL = f"{BASE_URL}/models"
EVALUATION_URL = f"{BASE_URL}/evaluation"
CONSOLE_URL = f"{BASE_URL}/console"

# ---------------------------------------------------------------------------
# Credenciais do Usuário Administrador de Teste (conforme PDF da prova)
# ---------------------------------------------------------------------------
ADMIN_USERNAME = os.environ.get("AMP_ADMIN_USER", "admin")
ADMIN_PASSWORD = os.environ.get("AMP_ADMIN_PASS", "Admin@123")

# ---------------------------------------------------------------------------
# Parâmetros de Espera (Requisito Geral #2 da prova)
# ---------------------------------------------------------------------------
# Espera implícita global obrigatória de 10 segundos.
IMPLICIT_WAIT_SECONDS = 10

# Espera explícita padrão para interações principais da interface.
EXPLICIT_WAIT_SECONDS = 10

# Esperas explícitas estendidas para fluxos assíncronos reais do sistema:
# - Avaliação de modelo (simulador: ~4s Na fila + ~12s Em execução = ~16s)
# - Streaming no Console de API (simulador: ~0.7s loading + 45ms por palavra)
EVALUATION_QUEUE_TO_RUNNING_TIMEOUT = 15
EVALUATION_COMPLETION_TIMEOUT = 35
CONSOLE_STREAMING_TIMEOUT = 25

# ---------------------------------------------------------------------------
# Metadados Fixos do Relatório Allure (Requisito Geral #4 da prova)
# ---------------------------------------------------------------------------
# Mantemos um único valor fixo de Epic em todos os 7 módulos para que a aba
# "Behaviors" do Allure agrupe todos os 21 casos sob a mesma raiz.
ALLURE_EPIC = "AI Management Platform"

# ---------------------------------------------------------------------------
# Itens esperados na barra de navegação lateral (Sidebar)
# ---------------------------------------------------------------------------
EXPECTED_NAVIGATION_MENU = [
    "Dashboard",
    "Gerenciamento de Servidor",
    "Gerenciamento de Token",
    "Estatísticas de Uso",
    "Gerenciamento de Modelo",
    "Avaliação de Modelo",
    "API Console",
]
