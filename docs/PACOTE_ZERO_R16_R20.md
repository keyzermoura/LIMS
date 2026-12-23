# Pacote Zero | R16 a R20
23/12/2026 · PR #6 · base 72f1cef · revisão técnica pendente

| Frente | Mudança e critério | Limite |
|---|---|---|
| R16 | O ORM adia a criação da FK de origem da amostra. O teste de migração exige as duas FKs validadas com SET NULL e rejeita o aviso de ciclo no Alembic. | Nenhuma migração histórica alterada neste bloco. |
| R17 | Aliases nas importações dos testes evitam a coleta de modelos como testes. | Manter inventário anterior e acrescentar a consulta pública negativa. |
| R18 | Após emitir V1, o teste PostgreSQL tenta mudar metadata em official_reports, exige o erro do trigger, confere o valor original e prossegue para V2. | Dados sintéticos. |
| R19 | Logs de acesso usam rota parametrizada na aplicação e formato sem URI ou Referer no Nginx. Docker desativa o log duplicado do Uvicorn. Smoke da CI procura marcador sintético nos dois serviços. | Não cobre proxies externos, logs de erro ou retenção. Decidir campos públicos e autorização de download do PDF com a instituição. |
| R20 | Após transferência negada, o teste verifica custódia e versão inalteradas antes da operação autorizada. | Ainda faltam confirmação bilateral, múltiplos itens, liberação parcial e validação ponta a ponta em navegador com laudo emitido. |

## Reprodução em ambiente descartável
Em backend, executar ruff check app tests, mypy app e pytest -q com LIMS_TEST_DATABASE_URL vazio e depois apontado para PostgreSQL 16 descartável com permissão de criar bancos. Em ambiente com proxy SOCKS, instalar socksio apenas no ambiente de testes. A CI deve executar Docker, smoke e Playwright. Aguardar revisão independente e decisão institucional. G0 pendente. Sem autorização de merge ou produção.

O teste de ping de webhook usa HTTPX MockTransport em memória e verifica o envio de um único evento ao destino sintético. Nenhum serviço externo é necessário para esse teste.
