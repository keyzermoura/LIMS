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
