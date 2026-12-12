# Pacote Zero — Parecer técnico PZ-R9

Data: 2026-12-12. PR #6. Gate G0 não aprovado.
Baseline main: 3b47b7251f50236131a1f0039c35facdf282fd3a.
Candidato testado: 74b95650a285809bd8ccc2573b95451324abf6f3.

## Evidências verificadas
CI 49000646654 e 49000642214: success, quatro jobs aprovados no mesmo SHA.
Job 150716371498: Alembic upgrade e check aprovados; SQLite 150 passed, 11 skipped, 14 warnings; PostgreSQL 161 passed, 14 warnings.
Job 150716371693: Docker, smoke HTTPS, 12 Playwright passed.
Job 150716371252: npm ci, audit (0 vulnerabilities), typecheck e build aprovados.
Job 150716371446: Bandit e pip-audit aprovados.
Artefatos: backend-test-results 16628432289 (sha256:3b58a139d08efc649ad1755a58ffd48f912f76b10b616a87f17ef067f1057426); playwright-evidence 16627692705 (sha256:64cb7ce864d8038961db45630ed95173f9d4b6b529841da387999d92377f29fb).
Lockfile: 246 entradas; nenhuma entrada com URL registry.npmjs.org sem integrity.
Comparação: 23 commits à frente, zero atrás, 14 arquivos alterados no candidato testado.

## Disposição
GO técnico para encaminhar a baseline candidata à revisão independente. NÃO autoriza merge, implantação, aprovação G0 ou implementação A–H.
A revisão independente ainda não ocorreu. Inventário de alterações não equivale a auditoria integral linha a linha. A publicação deste parecer gera novo SHA documental; confirmar CI desse SHA antes de merge.

## Pendências e riscos
- Revisão independente do diff, inclusive migrations históricas, downgrade e exposição pública de laudos.
- Reproduzir upgrade de banco com a função antiga efetivamente instalada em 0022; verificar imutabilidade de metadata diretamente. Os testes atuais não demonstram integralmente esse cenário.
- Investigar 14 warnings e 11 skips SQLite; não presumir sua aceitabilidade.
- E2E de laudo autêntico, autorização por perfil e fluxos laboratoriais completos ainda não demonstrados. Dois cenários de interface usam respostas simuladas.
- Avaliar política de divulgação, minimização de dados, tokens, logs e cache da API pública antes de produção.
- TLS de produção, backup/restore operacional, proteção da main e homologação institucional não demonstrados neste pacote.
- Nenhum acesso a banco de produção, nenhum merge autorizado.
