# PZ-R23 — Estabilização e qualificação integrada
Autorização expressa: 23/12/2026. Base: 8a722e53e277c222d208bcfb268b242e4bf79f63 (PR #6). G0 não aprovado. Sem merge ou produção.

## Baseline
CI 51324988598: 163 PostgreSQL, 151 SQLite (12 skips), 12 Playwright; SCA falhou por Pillow 13.0.0 / CVE-2026-137940. Não aceitar risco nem desativar scanner. Repositório anteriormente observado público; não inserir dados reais.

## Matriz de execução
| Frente | Critério de aceite | Evidência requerida | Estado inicial |
|---|---|---|---|
| A | SCA verde sem exceção | log por SHA, análise de alcance ImageMath | bloqueada |
| B | ambiente Python reproduzível | lock com hashes, instalação limpa e inventário | pendente |
| C | migração 0021/0022 com dados sintéticos preservados | contagens, FKs, hashes e restore | parcial |
| D | laudo V1/V2, imutabilidade, minimização e autorização | testes API/DB/browser, decisão institucional | parcial |
| E | transferência bilateral e negativa sem mutação | testes de custódia, múltiplos itens e liberação parcial | parcial |
| F | IQ/OQ/PQ com critérios e resultados separados | protocolos, logs, aceite de usuários | pendente |
| G | requisito → teste → SHA → execução | matriz reconciliada | iniciado |
| H | revisão independente | parecer de revisor distinto do implementador | pendente |

## Protocolo
IQ: instalação limpa, versões, migrações e paridade ORM. OQ: autorização negativa, integridade, retificação, confidencialidade, backup/restore em ambiente descartável. PQ: cenários representativos com usuários autorizados e dados fictícios. Registrar ambiente, SHA, pré-condições, resultado esperado/observado, evidência, desvios e responsável. Não inferir conformidade ISO/IEC 17025.
A execução de CI não equivale a homologação. A aprovação deste pacote não aprova G0.

## B3 — evidências verificadas em 23/12/2026
CI #513, SHA 037392699394f9c14f4e5726109dae1998263e3f: https://github.com/keyzermoura/LIMS/actions/runs/51426885099
- Backend aprovado: SQLite 151 passed/14 skipped; PostgreSQL 165 passed (dois casos adicionais em relação à baseline). Ruff, mypy e migrações aprovados pelo job.
- Frontend e Docker aprovados; Playwright 12 passed.
- Inventário Python publicado (artefato 17701984847); resultados backend 17704240099; E2E 17704111744. Conteúdo dos ZIPs ainda não inspecionado.
- Segurança: Bandit aprovado; pip-audit falhou com uma vulnerabilidade em Pillow 13.0.0 (CVE-2026-137940). Sem exceção.
- R23-C: preservação de usuário/amostra sintéticos em 0021/0022 aprovada na CI; não equivale à qualificação integral de banco legado ou restore.
- R23-D: commit 7850a0d1913f12307ce7a0935d87a7b5254d0e23 acrescenta comparação byte a byte do PDF V1 antes/depois da emenda, verificação SHA-256 de V1/V2 e distinção dos PDFs. Execução pendente.
- R23-B: inventário gerado; lock com hashes e instalação reproduzível pendentes.
- R23-E/F/H: cobertura bilateral, protocolos completos e revisão independente pendentes.
G0 não aprovado; sem autorização de merge ou produção.
