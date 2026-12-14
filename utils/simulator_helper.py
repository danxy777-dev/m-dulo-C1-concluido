# -*- coding: utf-8 -*-
"""
Utilitário de Controle de Estado do Simulador (utils/simulator_helper.py)
=========================================================================
Comunica-se com o endpoint `POST /api/reset` disponibilizado pelo simulador
(`2_aplicacao_alvo/server.py`) para restaurar os dados em memória ao estado
inicial antes de cada caso de teste.

Por que isso é essencial na suíte de 21 testes?
- O `test_07_create_server` cria o servidor "test-server-01".
- O `test_10_edit_server` renomeia "LLM-Dev-Test" para "updated-server-01".
- O `test_11_delete_server` EXCLUI "Claude-4 API Server".
- Posteriormente, `test_14_revoke_token`, `test_18_streaming_and_split_screen`
  e `test_21_api_console_complete_workflow` dependem de "Claude-4 API Server"
  estar ativo e presente na aplicação.

Compatibilidade com a prova oficial:
- Caso a aplicação oficial não possua `/api/reset`, a chamada falha de forma
  silenciosa e segura (retornando `False`), sem interromper a execução dos
  testes. Também pode ser desativada via variável de ambiente
  `AMP_SKIP_RESET=1`.
"""

import os
import urllib.error
import urllib.request

from utils.config import BASE_URL


def reset_simulator_data(base_url: str = BASE_URL) -> bool:
    """
    Solicita ao simulador a restauração dos dados iniciais em memória.

    Parâmetros:
        base_url: URL base da aplicação alvo (padrão: `utils.config.BASE_URL`).

    Retorna:
        bool: `True` se o simulador respondeu HTTP 200 confirmando o reset;
              `False` se o reset foi ignorado ou o endpoint não está disponível.
    """
    if os.environ.get("AMP_SKIP_RESET") == "1":
        return False

    url = f"{base_url.rstrip('/')}/api/reset"
    req = urllib.request.Request(url, data=b"", method="POST")
    try:
        with urllib.request.urlopen(req, timeout=3) as response:
            return response.status == 200
    except (urllib.error.URLError, TimeoutError, OSError):
        return False
