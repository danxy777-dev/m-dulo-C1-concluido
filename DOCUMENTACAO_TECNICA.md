# Documentação Técnica Completa — `amp_functional_testing`

Este documento descreve em profundidade a arquitetura, os padrões de projeto, as decisões técnicas, os componentes de código e a matriz completa dos **21 casos de teste** implementados para o **Módulo C1 (Testes Funcionais)** da **WSC2026 TP11 — Software Testing**.

---

## 1. Visão Geral da Arquitetura em Camadas (POM)

O projeto segue rigorosamente o padrão **Page Object Model (POM)** em 3 camadas desacopladas:

```text
+-----------------------------------------------------------------------+
|  CAMADA DE TESTES (test/*.py)                                         |
|  • Define classes e métodos com nomes exatos da prova                 |
|  • Declara metadados Allure (epic, feature, story, title, step)       |
|  • Orquestra ações de negócio e realiza asserções + screenshots       |
|  • ZERO seletores CSS/XPath, ZERO WebDriverWait direto, ZERO sleep()  |
+-----------------------------------+-----------------------------------+
                                    | usa
                                    v
+-----------------------------------------------------------------------+
|  CAMADA PAGE OBJECTS (pages/*.py)                                     |
|  • BasePage: abstrai WebDriverWait, cliques seguros, toasts, modais   |
|  • 8 páginas especializadas encapsulando 100% dos locators da SPA     |
|  • Retorna dados limpos (str, int, bool, list, dict) para os testes   |
+-----------------------------------+-----------------------------------+
                                    | usa
                                    v
+-----------------------------------------------------------------------+
|  CAMADA DE UTILITÁRIOS E INFRAESTRUTURA (utils/*.py + conftest.py)    |
|  • config.py          : URLs, credenciais, timeouts, menus, Allure    |
|  • allure_helper.py   : anexo padronizado de screenshots PNG          |
|  • clipboard_helper.py: leitura/limpeza da área de transferência Win32|
|  • simulator_helper.py: reset de estado em memória via POST /api/reset|
|  • conftest.py        : fixture do Chrome (implicit wait 10s) e hooks |
+-----------------------------------------------------------------------+
```

---

## 2. Decisões Técnicas e Soluções de Engenharia

### 2.1 Espera Implícita Global de 10s + Esperas Explícitas sem Conflito
- O Requisito Geral #2 exige **espera implícita global de 10s** (`driver.implicitly_wait(10)` em `conftest.py`) combinada com **esperas explícitas** (`WebDriverWait`) nas operações principais, sem `time.sleep()`.
- **Problema clássico do Selenium evitado:** quando a espera implícita de 10s está ativa, chamar `find_elements()` ou `EC.invisibility_of_element_located()` em elementos já removidos do DOM (por exemplo, um modal recém-fechado ou um bloco de erro `#server-form-error` que não apareceu) trava a thread por **10 segundos inteiros**. Como os toasts da aplicação duram apenas **4 segundos** (`setTimeout(() => el.remove(), 4000)`) e o estado `"Na fila"` de uma avaliação dura apenas **4 segundos**, esse travamento causaria falsos timeouts.
- **Solução adotada em `BasePage._without_implicit_wait()`:** um context manager que reduz temporariamente `implicitly_wait` para `0` **apenas** durante checagens de ausência/varredura (`wait_invisible`, `is_visible`, `wait_for_toast`, `find_elements_fast`) e restaura garantidamente `10s` no bloco `finally`. Assim, cumprimos a exigência dos 10s globais com execução rápida e zero falsos negativos.

### 2.2 Conformidade Estrita: Zero JavaScript (`execute_script()`)
O Requisito Geral #3 proíbe `execute_script()`. Dois pontos costumam levar candidatos a violar essa regra — ambos foram resolvidos de forma 100% nativa:
1. **Sliders de Temperatura e Top-P no Console de API (`test_18` e `test_21`):**
   O simulador fornece os inputs numéricos sincronizados `#temperature-input` e `#top-p-input` que disparam `setSlider()` no evento `change`. O `ApiConsolePage` seleciona todo o conteúdo (`Ctrl+A` + `Delete`), digita o valor decimal desejado e envia `Keys.TAB` para disparar `change` nativamente, aguardando explicitamente o rótulo `#temperature-value` / `#top-p-value` atualizar.
2. **Leitura da Área de Transferência (`test_13` e `test_19`):**
   Em vez de ler `navigator.clipboard.readText()` via JavaScript — e evitando o `tkinter.Tk()`, que cria uma janela oculta no Windows e rouba o foco do Chrome (fazendo o navegador rejeitar `navigator.clipboard.writeText`) — implementamos `utils/clipboard_helper.py` diretamente sobre a **API Win32 (`user32.dll` / `kernel32.dll`) via `ctypes`**, usando apenas a biblioteca padrão do Python, sem criar janelas e sem interferir no foco do Chrome.

### 2.3 Isolamento e Independência dos 21 Casos de Teste
Na execução sequencial completa dos 21 testes contra um servidor em memória:
- `test_07_create_server` cria `test-server-01` (uma segunda execução falharia com HTTP 409).
- `test_10_edit_server` renomeia `LLM-Dev-Test` para `updated-server-01`.
- `test_11_delete_server` exclui `Claude-4 API Server`, que é necessário nos testes `test_14`, `test_18` e `test_21`.

Para garantir que todos os 21 testes passem em qualquer ordem e possam ser reexecutados indefinidamente, a fixture `autouse` `reset_simulator_state` em `conftest.py` chama `POST /api/reset` antes de cada teste. Em ambientes sem esse endpoint (como o servidor oficial da prova), a função falha silenciosamente sem afetar o teste.

### 2.4 Notificações Toast Sobrepostas
No `test_17_model_comparison_and_export`, clicar em **Exportar PDF** e logo em seguida em **Exportar CSV** mantém dois toasts visíveis ao mesmo tempo no `#toast-container`. O método `BasePage.wait_for_toast(expected_substring=...)` percorre todos os `.toast` visíveis na tela e retorna exatamente o toast correspondente à ação atual, eliminando qualquer condição de corrida.

### 2.5 Padronização do Relatório Allure
Todos os 21 casos possuem:
- `@allure.epic("AI Management Platform")` (único épico unificado na aba *Behaviors*)
- `@allure.feature("<NomeDoModulo>")`
- `@allure.story("<ObjetivoDoTeste>")`
- `@allure.title("<IDDoCasoDeTeste>")`
- Blocos `with allure.step(...)` cobrindo tanto passos operacionais quanto cada asserção individual
- `attach_screenshot(driver, "<descricao consistente com a assercao>")` obrigatório dentro de **todas** as etapas de asserção
- Hook `pytest_runtest_makereport` em `conftest.py` que anexa automaticamente screenshot final e URL em caso de falha inesperada.

---

## 3. Descrição Detalhada dos Módulos de Código

### Camada `utils/`
| Arquivo | Responsabilidade |
|---|---|
| `utils/config.py` | Centraliza `BASE_URL` (via env `AMP_BASE_URL` ou padrão `http://localhost:8300`), todas as rotas da SPA, credenciais `admin` / `Admin@123`, tempos de espera (`10s` implícito, `10s` explícito, timeouts estendidos de avaliação e streaming), `ALLURE_EPIC` e lista do menu lateral. |
| `utils/allure_helper.py` | Fornece `attach_screenshot(driver, assertion_description)` para padronizar anexos PNG em todas as etapas de asserção. |
| `utils/clipboard_helper.py` | Fornece `clear_clipboard()` e `get_clipboard_text()` usando `ctypes` + Win32 (`OpenClipboard`, `EmptyClipboard`, `GetClipboardData(CF_UNICODETEXT)`). |
| `utils/simulator_helper.py` | Fornece `reset_simulator_data()` chamando `POST /api/reset` com tratamento seguro para ambientes sem reset ou com `AMP_SKIP_RESET=1`. |

### Camada `pages/` (POM)
| Arquivo | Classe | Principais Métodos e Encapsulamentos |
|---|---|---|
| `pages/base_page.py` | `BasePage` | `open_url`, `wait_url_contains`, `wait_visible`, `wait_clickable`, `wait_invisible`, `click`, `type_text`, `select_by_*`, `get_element_colors`, `wait_for_toast`, `confirm_dialog`, `cancel_dialog`, `_without_implicit_wait`. |
| `pages/login_page.py` | `LoginPage` | `open`, `enter_username`, `enter_password`, `click_login`, `login`, `login_as_admin`, `get_error_message`, `wait_until_loaded`, `is_on_login_page`. |
| `pages/register_page.py` | `RegisterPage` | `open`, `enter_username`, `enter_email`, `enter_password`, `enter_confirm_password`, `click_show_passwords`, `click_register`, `get_*_error`. |
| `pages/dashboard_page.py` | `DashboardPage` | `open_direct`, `wait_until_loaded`, `get_page_title`, `get_current_username`, `get_navigation_menu_items`, `open_user_dropdown`, `click_logout_button`, `logout`. |
| `pages/server_management_page.py` | `ServerManagementPage` | `navigate_via_menu`, `open_create_modal`, `fill_server_form`, `create_server`, `search_server`, `get_first_server_name_by_status`, `get_server_status`, `get_server_status_badge_color`, `get_power_button_text`, `has_action_button`, `click_start/stop/edit/delete_server`, `wait_until_status_is`, `wait_until_server_removed`. |
| `pages/token_management_page.py` | `TokenManagementPage` | `navigate_via_menu`, `open_apply_token_modal`, `select_associated_server`, `select_permission_scope`, `select_validity_period`, `apply_token`, `get_first_token_info`, `get_token_id_by_server`, `get_expiring_soon_token_id`, `get_token_status_badge_color`, `click_copy_by_*`, `click_revoke_by_token_id`, `renew_token`, `wait_until_token_status_is`, `wait_until_token_validity_is`. |
| `pages/usage_statistics_page.py` | `UsageStatisticsPage` | `navigate_via_menu`, `get_overview_cards`, `is_api_trend_chart_visible`, `is_service_type_pie_chart_visible`, `get_call_details_record_count`. |
| `pages/model_evaluation_page.py` | `ModelEvaluationPage` | `navigate_via_menu`, `switch_to_comparison_tab`, `open_create_evaluation_wizard`, `wizard_select_models_and_next`, `wizard_select_dataset_and_next`, `wizard_configure_dimensions_and_next`, `wizard_submit`, `wait_for_new_evaluation_card`, `get_evaluation_status`, `wait_evaluation_running`, `wait_evaluation_completed`, `is_view_results_button_visible`, `open_model_selector`, `select_comparison_model`, `is_start_comparison_enabled`, `click_start_comparison`, `get_compared_models`, `click_export_pdf`, `click_export_csv`. |
| `pages/api_console_page.py` | `ApiConsolePage` | `navigate_via_menu`, `configure_request`, `set_temperature`, `set_top_p`, `get_current_parameters`, `click_send_request`, `wait_left_sending_state`, `wait_left_response_complete`, `get_left_token_usage`, `enable_split_compare`, `select_right_server`, `click_right_send_request`, `wait_right_response_complete`, `save_as_preset`, `get_preset_options`, `select_preset`, `get_history_count`, `get_history_ids`, `click_favorite_history_item`, `is_history_item_favorited`, `delete_history_item`, `search_history`, `click_first_history_item_to_restore`. |

---

## 4. Matriz Completa de Rastreabilidade dos 21 Casos de Teste

| # | Módulo (Feature) | Classe / Método | Objetivo | Validações Principais (Asserções) |
|---|---|---|---|---|
| 01 | `AuthFeatures` | `TestAuthFeatures.test_01_login_correct_credentials` | Login com credenciais corretas | Página navega para Dashboard (`#page-title == "Dashboard"`), usuário `admin` no topo direito, 7 itens completos no menu lateral, URL sem `/login`. |
| 02 | `AuthFeatures` | `TestAuthFeatures.test_02_login_incorrect_password` | Login com senha incorreta | URL permanece em `/login`, erro `"Nome de usuário ou senha inválidos"`. |
| 03 | `AuthFeatures` | `TestAuthFeatures.test_03_register_duplicate_username` | Registro com usuário duplicado | Clica em Mostrar senha em ambos os campos, erro `"Nome de usuário já existe"`. |
| 04 | `AuthFeatures` | `TestAuthFeatures.test_04_register_invalid_email` | Validação de formato de e-mail | Clica em Mostrar senha em ambos os campos, erro `"Por favor, insira um endereço de e-mail válido"`. |
| 05 | `AuthFeatures` | `TestAuthFeatures.test_05_register_weak_password` | Validação de força de senha | Senha fraca de 8 dígitos (`12345678`) exibe aviso `"Pelo menos 8 caracteres, com letras maiúsculas/minúsculas e números"`. |
| 06 | `AuthFeatures` | `TestAuthFeatures.test_06_user_logout` | Logout e proteção de rota | Logout via dropdown redireciona para `/login`; acesso direto a `/dashboard` redireciona para `/login`. |
| 07 | `ServerFeatures` | `TestServerFeatures.test_07_create_server` | Criar servidor e pesquisar | Toast `"Servidor criado"`, `test-server-01` listado antes da pesquisa com status `"Parado"`, após pesquisa exibe exatamente 1 registro. |
| 08 | `ServerFeatures` | `TestServerFeatures.test_08_start_server` | Iniciar servidor parado | Toast `"Servidor iniciado"`, status `"Parado"` → `"Em execução"`, cor CSS do selo muda, botão `"Iniciar"` → `"Parar"`. |
| 09 | `ServerFeatures` | `TestServerFeatures.test_09_stop_server` | Parar servidor em execução | Diálogo Confirmar, toast `"Servidor parado"`, status `"Em execução"` → `"Parado"`, cor CSS muda, botão `"Parar"` → `"Iniciar"`. |
| 10 | `ServerFeatures` | `TestServerFeatures.test_10_edit_server` | Editar servidor `LLM-Dev-Test` | Toast `"Servidor atualizado"`, nome atualizado para `"updated-server-01"`, descrição `"Descrição atualizada"`. |
| 11 | `ServerFeatures` | `TestServerFeatures.test_11_delete_server` | Excluir servidor `Claude-4 API Server` | Cancelar fecha diálogo mantendo item; Confirmar exibe `"Servidor excluído"`, remove da lista e reduz total em 1. |
| 12 | `TokenFeatures` | `TestTokenFeatures.test_12_apply_token` | Solicitar novo token | Toast `"Token solicitado com sucesso"`, novo registro no topo, status `"Ativo"`, servidor `"GPT-5 Production"`, validade `"60 dias"` / `"Expira em 60 dias"`. |
| 13 | `TokenFeatures` | `TestTokenFeatures.test_13_copy_token` | Copiar token (`Gemini-3 Server`) | Toast `"Copiado para a área de transferência"`, conteúdo do clipboard corresponde ao regex `^sk-[a-zA-Z0-9]+$`. |
| 14 | `TokenFeatures` | `TestTokenFeatures.test_14_revoke_token` | Revogar token (`Claude-4 API Server`) | Confirmar diálogo, toast `"Token revogado"`, status `"Ativo"` → `"Revogado"`, cor CSS do selo muda. |
| 15 | `DashboardFeatures` | `TestDashboardFeatures.test_15_dashboard_data_display` | Exibição de Estatísticas de Uso | 4 cartões no topo com valores não vazios, gráfico de Tendência SVG visível, gráfico de pizza SVG visível, Detalhes de Chamada com `>= 40` registros (48 no simulador). |
| 16 | `ModelEvaluationFeatures` | `TestModelEvaluationFeatures.test_16_create_evaluation_task` | Criar tarefa de avaliação (Wizard 4 passos) | Ciclo real `Na fila` → `Em execução` → `Concluído` (100%) e exibição do botão `"Ver Resultados"` abaixo da barra de progresso. |
| 17 | `ModelEvaluationFeatures` | `TestModelEvaluationFeatures.test_17_model_comparison_and_export` | Comparação de 3 modelos e exportação | Botão `"Iniciar Comparação"` desabilitado com `< 2` modelos; tabela exibe `GPT-5`, `Claude-4`, `Gemini-3`; toasts `"Exportando relatório PDF (simulado)"` e `"Exportando relatório CSV (simulado)"`. |
| 18 | `ApiConsoleFeatures` | `TestApiConsoleFeatures.test_18_streaming_and_split_screen` | Streaming e Comparação Dividida | Botão muda para `"Enviando..."`, estatísticas de tokens exibidas (`Prompt`, `Completion`, `Total`), painel esquerdo preservado no split, painel direito carrega resposta independente do `Claude-4`, histórico incrementa automaticamente. |
| 19 | `IntegrationFlows` | `TestIntegrationFlows.test_19_login_create_server_token_logout` | Fluxo E2E Servidor + Token + Logout | Cria e inicia `integration-server` (`Parado` → `Em execução`), solicita token leitura 15 dias (`Ativo`, `Expira em 15 dias`), copia token (`sk-...`) e faz logout. |
| 20 | `IntegrationFlows` | `TestIntegrationFlows.test_20_token_expiry_warning_and_renewal` | Aviso de expiração e renovação | Localiza token com etiqueta amarela `"Expiring Soon"`, renova para 45 dias, valida atualização de validade (`45 dias`), status `"Ativo"` e remoção da etiqueta de aviso. |
| 21 | `IntegrationFlows` | `TestIntegrationFlows.test_21_api_console_complete_workflow` | Fluxo completo do Console de API | Envia Request A (`GPT-5 Production`), salva preset `"Java Code Generation"` (`coding`), compara com `Claude-4`, favorita item (estrela visível), exclui item (desaparece), pesquisa `"quicksort"` (filtra e restaura parâmetros), seleciona `"Java Code Generation"` (preenche automaticamente todos os 7 parâmetros salvos). |

---

## 5. Diferenças Mapeadas entre o Simulador e o PDF Original em Inglês

| Aspecto | Simulador do Kit (`2_aplicacao_alvo`) | Prova Oficial (PDF EN / Servidor `192.168.20.130:8300`) |
|---|---|---|
| **URL** | `http://localhost:8300` | `http://192.168.20.130:8300` (alterável via `AMP_BASE_URL`) |
| **Idioma da UI e Toasts** | Português (ex.: `"Servidor criado"`, `"Em execução"`, `"Parado"`, `"Ativo"`, `"Revogado"`, `"Concluído"`), exceto a etiqueta `"Expiring Soon"` e labels de tokens (`Prompt Tokens`, `Completion Tokens`, `Total Tokens`) que seguem o inglês do PDF. | Pode estar em Inglês (`"Server created"`, `"Running"`, `"Stopped"`, `"Active"`, `"Revoked"`, `"Completed"`). |
| **Tabela de Detalhes de Chamada (`test_15`)** | Exibe todos os 48 registros em uma tabela rolável (sem paginação). | Pode possuir paginação (caso haja paginação na prova real, somar os registros de todas as páginas em `UsageStatisticsPage.get_call_details_record_count()`). |
| **Reset de Dados** | Expõe `POST /api/reset` em memória. | Não possui `/api/reset`; basta definir `AMP_SKIP_RESET=1` (ou deixar o fallback silencioso). |
| **Seletores DOM** | IDs e classes semânticas estáveis (`#create-server-btn`, `tr.server-row`, etc.). | Inspecionar a aplicação real no dia da prova e atualizar apenas os locators em `pages/*.py`. |
