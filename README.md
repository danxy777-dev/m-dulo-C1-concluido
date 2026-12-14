# AMP Functional Testing — WSC2026 TP11 Módulo C1

Projeto completo de automação de testes funcionais web para a **Plataforma de Gerenciamento de IA (AI Management Platform — AMP)**, desenvolvido conforme os requisitos do **Módulo C1 (Testes Funcionais)** da competição **WorldSkills 2026 (TP11 — Software Testing)**, utilizando **Python + Selenium + Pytest + Allure** sob a arquitetura **Page Object Model (POM)**.

---

## 1. Estrutura do Projeto

```text
amp_functional_testing/
├── conftest.py                       # Fixtures do Pytest (Chrome WebDriver, implicit wait 10s, reset do simulador, evidência de falha)
├── pytest.ini                        # Configuração de descoberta automática dos 7 módulos (21 casos) em test/
├── README.md                         # Guia rápido de uso, execução e adaptação para a prova real
├── DOCUMENTACAO_TECNICA.md           # Documentação técnica detalhada da arquitetura, POM, utilitários e matriz dos 21 testes
├── utils/                            # Camada de utilitários reutilizáveis (separada dos testes e das páginas)
│   ├── __init__.py
│   ├── config.py                     # URLs, credenciais, timeouts e constantes globais (fácil troca simulador <-> prova)
│   ├── allure_helper.py              # Captura e anexo padronizado de screenshots PNG nas etapas de asserção
│   ├── clipboard_helper.py           # Leitura/limpeza do clipboard via API Win32 (ctypes) sem JS e sem roubar foco
│   └── simulator_helper.py           # Restauração automática dos dados do simulador via POST /api/reset
├── pages/                            # Camada Page Object Model (POM) — encapsulamento total de seletores e ações
│   ├── __init__.py
│   ├── base_page.py                  # Classe base com esperas explícitas, toasts, diálogos e controle seguro de espera implícita
│   ├── login_page.py                 # Tela /login (autenticação e validação de erro)
│   ├── register_page.py              # Tela /register (cadastro, mostrar senha e validações de formulário)
│   ├── dashboard_page.py             # Tela /dashboard, cabeçalho, barra de navegação lateral e logout
│   ├── server_management_page.py     # Tela /servers (CRUD de servidores, Iniciar/Parar, pesquisa e selos de status)
│   ├── token_management_page.py      # Tela /tokens (solicitar, copiar, revogar e renovar tokens Expiring Soon)
│   ├── usage_statistics_page.py      # Tela /usage (4 cartões, gráficos SVG de tendência e pizza, tabela de chamadas)
│   ├── model_evaluation_page.py      # Tela /evaluation (Wizard em 4 passos, progresso em tempo real, comparação e exportação)
│   └── api_console_page.py           # Tela /console (streaming, tela dividida, predefinições e barra de histórico)
├── test/                             # Camada de Casos de Teste (7 módulos, 21 casos oficiais da prova)
│   ├── __init__.py
│   ├── auth_features.py              # TestAuthFeatures (test_01 a test_06)
│   ├── server_features.py            # TestServerFeatures (test_07 a test_11)
│   ├── token_features.py             # TestTokenFeatures (test_12 a test_14)
│   ├── dashboard_features.py         # TestDashboardFeatures (test_15)
│   ├── model_evaluation_features.py  # TestModelEvaluationFeatures (test_16 e test_17)
│   ├── api_console_features.py       # TestApiConsoleFeatures (test_18)
│   └── integration_flows.py          # TestIntegrationFlows (test_19 a test_21)
├── allure-results/                   # Dados brutos JSON + screenshots gerados pelo Pytest/Allure
└── report/                           # Relatório HTML final do Allure (pronto para abrir e avaliar)
```

---

## 2. Conformidade com os Requisitos da Prova

| Requisito Geral (PDF WSC2026 TP11 C1) | Como foi implementado |
|---|---|
| **1. Design POM em camadas** | Separação estrita entre `pages/` (todos os 8 scripts POM + `BasePage`), `test/` (todos os 7 scripts de teste) e `utils/`. Nenhum seletor CSS/XPath ou `WebDriverWait` fica exposto nos arquivos de teste. |
| **2. Mecanismos de espera** | Espera implícita global de **10 segundos** em `conftest.py` (`driver.implicitly_wait(10)`) + **esperas explícitas** (`WebDriverWait` + `EC`) em todas as interações principais. **Zero `time.sleep()` hardcoded.** |
| **3. Proibição de JavaScript** | **Nenhuma chamada a `execute_script()`** em todo o projeto. Sliders de Temperatura/Top-P são controlados via input sincronizado + `Keys.TAB` e o clipboard é lido via API nativa Win32 (`ctypes`). |
| **4. Metadados do Relatório Allure** | Todos os 21 casos contêm `@allure.epic("AI Management Platform")`, `@allure.feature(...)`, `@allure.story(...)`, `@allure.title(...)`, etapas `with allure.step(...)` para ações e asserções, e **screenshot PNG obrigatória em cada asserção** com nome consistente à descrição. |
| **5. Exportação do Relatório Allure** | Relatório HTML gerado e salvo diretamente na pasta `report/` com todos os 21 testes, etapas, status e capturas de tela. |
| **6. Estabilidade e rastreabilidade** | Fixture automática reseta o simulador antes de cada teste (isolamento completo) e hook do Pytest anexa screenshot + URL automaticamente em caso de falha inesperada. |

---

## 3. Como Executar

### Pré-requisitos
- **Python 3** com `selenium`, `pytest` e `allure-pytest` instalados.
- **Google Chrome** compatível com o ChromeDriver (gerenciado automaticamente pelo Selenium Manager).
- **Java + Allure Commandline** no `PATH` (`allure --version`).

### Passo 1 — Iniciar a aplicação-alvo (Simulador)
Execute o arquivo `iniciar_aplicacao.bat` na pasta do simulador (ou via terminal):
```powershell
python X:\WSC2026_TP11_MC1_kit\2_aplicacao_alvo\server.py
```
A aplicação ficará disponível em `http://localhost:8300/login` (usuário `admin` / senha `Admin@123`).

### Passo 2 — Executar todos os 21 testes com coleta do Allure
Dentro da pasta `amp_functional_testing`:
```powershell
python -m pytest --alluredir=allure-results --clean-alluredir
```

Para executar apenas um módulo ou um teste específico:
```powershell
python -m pytest test/auth_features.py
python -m pytest test/integration_flows.py::TestIntegrationFlows::test_21_api_console_complete_workflow
```

### Passo 3 — Gerar e abrir o relatório HTML do Allure
```powershell
allure generate allure-results -o report --clean
allure open report
```

---

## 4. Adaptação do Simulador para o Ambiente Oficial da Prova

Como este projeto foi desenvolvido e validado contra o **simulador do kit de treino** (`http://localhost:8300`, interface em Português), ao levar o código para o servidor oficial da prova (`http://192.168.20.130:8300`):

1. **Trocar a URL base sem alterar código de teste:**
   ```powershell
   $env:AMP_BASE_URL = "http://192.168.20.130:8300"
   $env:AMP_SKIP_RESET = "1"
   ```
   Ou edite `DEFAULT_BASE_URL` diretamente em `utils/config.py`.
2. **Inspecionar seletores e textos de interface:**
   Na aplicação real da competição (que pode estar em Inglês, conforme `WSC2026_TP11_MC1_actual_en.pdf`), basta ajustar os locators nos arquivos de `pages/` e as strings esperadas (ex.: `"Server created"` vs. `"Servidor criado"`), mantendo 100% intacta a arquitetura POM, a estrutura das classes e os nomes obrigatórios dos 21 métodos de teste.

Para mais detalhes técnicos, consulte [DOCUMENTACAO_TECNICA.md](DOCUMENTACAO_TECNICA.md).
