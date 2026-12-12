# Pacote Zero — recuperação da baseline

Base: main `3b47b7251f50236131a1f0039c35facdf282fd3a`. Gate G0 não aprovado. Sem merge ou intervenção em produção.

## Evidências anteriores
CI 45049875403: falha Alembic ao registrar revisão 0022 em VARCHAR(32); npm ci falhou por dependências Playwright ausentes; Docker bloqueado pelo mesmo npm ci. Bandit e pip-audit passaram.

## Alterações candidatas
- Preservar ID da revisão 0022, ampliar coluna de versionamento para TEXT antes do registro, sem remover guardas de laudos.
- Remover opção ineficaz de env.py e adicionar regressão de upgrade/downgrade/reaplicação em PostgreSQL descartável.
- Reconciliar entradas Playwright 1.49.0 no lockfile. Entradas candidatas construídas sem acesso ao registry; integridades ainda precisam ser obtidas via npm e verificadas. Não considerar lockfile final validado.
- Publicar JUnit backend e adicionar auditoria npm na CI.

## Pendências bloqueadoras
Executar CI completa, confirmar paridade ORM, testes PostgreSQL e SQLite, build frontend/Docker e smoke. Regenerar lockfile com npm em ambiente com registry e revisar integridades. Integrar Playwright E2E após verificar configuração e ambiente. Verificar bancos existentes somente por inventário autorizado; nenhum acesso a produção realizado. Definir proteção de main separadamente. Não aprovar merge antes de evidências e revisão.

## Rodada 2
CI 48996272825: upgrade, check, SQLite, npm ci, Docker build e seed aprovados; PostgreSQL 158 aprovados e 3 falhas por OLD.attributes inexistente. ORM mapeia attributes para metadata. Corrigidos migration 0022 e SQL 003. Smoke apontava HTTP em vez de HTTPS; ajustado para 8443 com exceção TLS restrita à CI local. Correções aguardam validação. npm audit reportou 4 altas e 1 moderada; atualização e regeneração oficial do lockfile pendentes. Bancos já marcados em 0022 exigirão estratégia de migration corretiva antes de implantação; não alterar produção.

## Rodadas 3–6
Workflow candidato 48998054638 aprovado (registry, npm ci, audit, typecheck, build). Artefato 16626373160 promovido pelo workflow 48998396630, commit 0294b1c: React Router DOM 7.18.7, Zod 4.6.7, resolvers 5.9.2, Playwright 1.65.1. Docker smoke aprovado na CI 48998059777. Migration 0023 e testes atualizados em 3f1e4ae/f8afc8d; validação final pendente. E2E Chromium/Firefox integrado em e857ddc; cobertura atual limitada a duas verificações de interface, não equivale à validação de fluxos laboratoriais. Workflows temporários removidos em 789bde0/a1b8193. Gate G0 não aprovado; sem merge ou acesso a produção. Aguardar CI do HEAD e revisão independente antes de recomendar merge.
