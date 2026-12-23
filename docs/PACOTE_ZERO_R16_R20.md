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

## Verificação local de 23/12/2026
No commit 6083b9b, PostgreSQL 16.2 descartável aprovou 163 casos. SQLite aprovou 151 e ignorou 12 exclusivos de PostgreSQL. Sem avisos de coleta. Ruff e mypy passaram. A execução inicial com proxy exigiu socksio local. O teste de ping que usava serviço externo foi substituído por transporte em memória antes da rodada final.

A [CI inicial](https://github.com/keyzermoura/LIMS/actions/runs/51324630426) sinalizou três dependências npm e Pillow 13.0.0. Atualizados no lockfile Vite 6.4.6, semver 6.3.2 e postcss-selector-parser 6.1.6. Build local passou e npm audit fix reportou zero alertas. O [registro de Pillow](https://github.com/advisories/GHSA-rr9w-vmjp-9cg9) corresponde a CVE-2026-137940. PyPI não indicava versão corrigida na consulta. Não foi encontrado uso direto de ImageMath em backend/app. Isso não exclui uso indireto. Manter pip-audit bloqueante, acompanhar a correção e repetir a auditoria, geração de PDF e QR Code após atualização. Não há aceite do risco.
