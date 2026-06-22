# 🧠 05-FINDINGS.md: Memória Técnica e Log de Autocura

## 🎯 1. Propósito e Uso
Este arquivo é o Cérebro de Recuperação do projeto. Sempre que ocorrer um erro de execução (seja em rotas Python ou no carregamento de arquivos locais), bug visual no layout Glassmorphic ou inconsistência de lógica na indexação, o erro deve ser documentado aqui antes de solicitar a correção à IA.

---

## 📋 2. Log de Incidentes e Erros (The Log)

| Data | Sessão (VCC) | Descrição do Erro / Traceback | Causa Raiz | Correção Cirúrgica Aplicada |
| :--- | :--- | :--- | :--- | :--- |
| 22/06/2026 | VCC-01 | `UnicodeEncodeError: 'charmap' codec can't encode character '\U0001f4e5'` | O console do Windows CMD/PowerShell utiliza codificação padrão `cp1252`, que não suporta caracteres emoji (como 📥 e ✅). | Criada a função helper `safe_print` que intercepta erros de codificação, remove ou substitui emojis e envia string compatível para o console. |
| 22/06/2026 | VCC-01 | `PermissionError: [WinError 32] O arquivo já está sendo usado por outro processo` | Conexões SQLite em `app.py` não eram explicitamente finalizadas via `.close()`. O context manager `with sqlite3.connect` do Python gerencia transações, mas não fecha a conexão imediatamente, bloqueando o arquivo no Windows. | Alterado o backend para fechar explicitamente todas as conexões em blocos `finally` e atualizada a limpeza de testes para usar `shutil.rmtree(..., ignore_errors=True)`. |

---

## 🔬 3. Análise de Causa Raiz (Root Cause) e Padrões

*   **Padrão Detectado**: Problemas de compatibilidade entre sistemas operacionais (Windows vs Linux/macOS) relacionados a codificação de saída do terminal e travas rígidas de arquivo (`WinError 32`).
*   **Ação Preventiva**: Sempre fechar handles de arquivos e conexões de banco de dados explicitamente, e evitar a impressão direta de caracteres especiais não-ASCII em logs de terminal em produção local.

---

## 💡 4. Decisões Técnicas e Trade-offs (Findings)

*   **Decisões de Persistência**: Banco SQLite + diretório de uploads local. Garante velocidade, conformidade estrita e operação autônoma sem internet.
*   **Decisões de Layout**: Front-end em página única (`index.html`) com Vanilla CSS contido. Reduz o tráfego de assets e simplifica o deploy em servidores de desenvolvimento locais.

---

## 🚧 5. Dívida Técnica e Lições Aprendidas

*   **Lição**: Testes no Windows exigem cuidado extra com a liberação de recursos em teardowns de teste.
*   **Dívida**: O carregamento assíncrono e preview inline de arquivos pesados (PDFs/Imagens) será mapeado no próximo ciclo de melhoria contínua (PDCA).