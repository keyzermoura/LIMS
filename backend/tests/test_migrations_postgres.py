"""Testes das migrações Alembic contra PostgreSQL real (upgrade/downgrade).

A suíte de integração usa `create_all` + scripts SQL; ela NÃO exercita as
migrações. Estes testes preenchem essa lacuna: cada teste cria um banco
descartável, executa o Alembic como em produção (processo separado, lendo
`DATABASE_URL`) e remove o banco ao final.

Só rodam com `LIMS_TEST_DATABASE_URL` apontando para um PostgreSQL cujo usuário
possa criar bancos (o serviço `postgres` do CI cumpre isso).
"""

from __future__ import annotations

import os
import subprocess
import sys
from collections.abc import AsyncIterator
from pathlib import Path
from uuid import uuid4

import pytest
from sqlalchemy import text
from sqlalchemy.engine import make_url
from sqlalchemy.exc import DBAPIError
from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine
from sqlalchemy.pool import NullPool

POSTGRES_URL = os.getenv("LIMS_TEST_DATABASE_URL")
BACKEND_DIR = Path(__file__).resolve().parents[1]

pytestmark = pytest.mark.skipif(
    not POSTGRES_URL, reason="requer LIMS_TEST_DATABASE_URL (PostgreSQL real)"
)

PRE_PHASE1 = "0003_audit_export"
PHASE1 = "0004_fase1_solic_receb"
PHASE2 = "0005_fase2_execucao_lab"
PHASE3 = "0006_fase3_revisao_laudos"
PHASE4 = "0008_fase4_capa"
PHASE5 = "0009_fase5_notifications"
PHASE5_2 = "0010_fase5_instrument_data"
PHASE5_3 = "0011_fase5_guards_integridade"
PHASE5_HEAD = "0012_fase5_webhooks"
PHASE6_1 = "0013_fase6_laudos_emendas"
PHASE6_HEAD = "0014_fase6_mfa_totp"
PHASE7_HEAD = "0018_fase7_cep_westgard"
PHASE8_PREV = "0021_fase8_mfa_secret_text"
PHASE8_HEAD = "0023_report_guard_reconcile"
LONG_REVISION = "0022_official_reports_attributes_immutable"

PHASE1_TABLES = {
    "solicitations",
    "solicitation_items",
    "receipts",
    "receipt_items",
    "custody_objects",
    "custody_events",
    "checklist_templates",
    "checklist_criteria",
    "checklist_answers",
    "receipt_decisions",
    "coordination_reviews",
}
PHASE1_ENUMS = {
    "solicitation_status",
    "receipt_status",
    "presentation_status",
    "conference_status",
    "receipt_decision",
    "custody_object_status",
    "custody_event_type",
    "criterion_class",
    "checklist_result",
    "coordination_review_status",
}

PHASE2_TABLES = {
    "test_methods",
    "laboratory_equipment",
    "test_executions",
}
PHASE2_ENUMS = {
    "equipment_calibration_status",
    "execution_status",
}

PHASE3_TABLES = {
    "test_reviews",
    "official_reports",
    "test_attachments",
}
PHASE4_TABLES = {
    "analyst_qualifications",
    "training_records",
    "uncertainty_budgets",
    "capa_action_items",
}
PHASE4_ENUMS = {
    "qualification_status",
    "decision_rule_type",
    "conformity_status",
    "capa_source_type",
    "capa_action_type",
    "capa_item_status",
    "capa_effectiveness_status",
}
PHASE5_TABLES = {
    "notifications",
    "instrument_data_imports",
    "webhook_subscriptions",
    "webhook_deliveries",
}
PHASE5_ENUMS = {
    "notification_severity",
    "notification_category",
    "instrument_file_format",
    "instrument_import_status",
}
PHASE7_TABLES = {
    "reagents",
    "reagent_batches",
    "test_execution_reagent_usages",
    "oos_investigations",
    "storage_locations",
    "sample_storage_movements",
    "sample_retentions",
    "sample_disposal_records",
    "qc_runs",
}
PHASE8_TABLES = {
    "service_clients",
    "idempotency_keys",
    "integration_outbox",
}
PHASE7_ENUMS = {
    "reagent_type",
    "reagent_grade",
    "reagent_batch_status",
    "deviation_type",
    "oos_investigation_status",
    "oos_root_cause_category",
    "storage_location_type",
    "retention_type",
    "retention_status",
    "disposal_method",
    "qc_status",
}


def _alembic(url: str, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "alembic", *args],
        cwd=BACKEND_DIR,
        env={**os.environ, "DATABASE_URL": url},
        capture_output=True,
        text=True,
        timeout=240,
        check=False,
    )


def _ok(url: str, *args: str) -> str:
    result = _alembic(url, *args)
    assert result.returncode == 0, (
        f"alembic {' '.join(args)} falhou ({result.returncode})\n"
        f"--- stdout ---\n{result.stdout}\n--- stderr ---\n{result.stderr}"
    )
    return result.stdout + result.stderr


@pytest.fixture
async def migration_url() -> AsyncIterator[str]:
    """Banco PostgreSQL descartável, isolado por teste."""
    assert POSTGRES_URL
    base = make_url(POSTGRES_URL)
    name = f"lims_mig_{uuid4().hex[:12]}"
    admin = create_async_engine(base, isolation_level="AUTOCOMMIT", poolclass=NullPool)
    async with admin.connect() as conn:
        await conn.execute(text(f'CREATE DATABASE "{name}"'))
    try:
        yield base.set(database=name).render_as_string(hide_password=False)
    finally:
        async with admin.connect() as conn:
            await conn.execute(text(f'DROP DATABASE IF EXISTS "{name}" WITH (FORCE)'))
        await admin.dispose()


def _engine(url: str) -> AsyncEngine:
    return create_async_engine(url, poolclass=NullPool)


async def _scalars(url: str, sql: str, **params: object) -> list[object]:
    engine = _engine(url)
    try:
        async with engine.connect() as conn:
            return list((await conn.execute(text(sql), params)).scalars())
    finally:
        await engine.dispose()


async def _tables(url: str) -> set[str]:
    rows = await _scalars(url, "SELECT tablename FROM pg_tables WHERE schemaname = 'public'")
    return {str(r) for r in rows}


async def _enum_counts(url: str) -> dict[str, int]:
    rows = await _scalars(
        url,
        "SELECT typname FROM pg_type t JOIN pg_namespace n ON n.oid = t.typnamespace "
        "WHERE t.typtype = 'e' AND n.nspname = 'public'",
    )
    counts: dict[str, int] = {}
    for r in rows:
        counts[str(r)] = counts.get(str(r), 0) + 1
    return counts


async def _insert_legacy_sample(url: str, *, serial: str | None, lot: str | None) -> None:
    """Insere usuário e amostra no schema pré-Fase 1 (colunas legadas)."""
    user_id, sample_id = uuid4(), uuid4()
    engine = _engine(url)
    try:
        async with engine.begin() as conn:
            await conn.execute(
                text(
                    "INSERT INTO users (id, username, email, full_name, role, "
                    "hashed_password, is_active, password_changed_at) VALUES "
                    "(:id, :u, :e, 'Usuario Legado', 'TECNICO', 'x', true, now())"
                ),
                {"id": user_id, "u": f"legado_{uuid4().hex[:6]}", "e": f"{uuid4().hex[:6]}@x.org"},
            )
            await conn.execute(
                text(
                    "INSERT INTO device_samples (id, accession_number, serial_number, "
                    "lot_number, manufacturer, commercial_name, status, received_at, "
                    "received_by_id, version) VALUES (:id, :acc, :serial, :lot, 'Fab', "
                    "'Produto', 'RECEBIDO', now(), :uid, 1)"
                ),
                {
                    "id": sample_id,
                    "acc": f"LIMS-2026-{uuid4().hex[:6].upper()}",
                    "serial": serial,
                    "lot": lot,
                    "uid": user_id,
                },
            )
    finally:
        await engine.dispose()


async def test_upgrade_head_creates_schema_without_drift(migration_url: str) -> None:
    _ok(migration_url, "upgrade", "head")

    assert await _tables(migration_url) >= (
        PHASE1_TABLES
        | PHASE2_TABLES
        | PHASE3_TABLES
        | PHASE4_TABLES
        | PHASE5_TABLES
        | PHASE7_TABLES
        | PHASE8_TABLES
    )

    # Cada enum nativo deve existir exatamente uma vez (regressão: receipt_decision
    # é compartilhado por duas tabelas e já foi criado em duplicidade).
    counts = await _enum_counts(migration_url)
    for enum_name in PHASE1_ENUMS | PHASE2_ENUMS | PHASE4_ENUMS | PHASE5_ENUMS | PHASE7_ENUMS:
        assert counts.get(enum_name) == 1, f"enum {enum_name}: {counts.get(enum_name)}"

    # Guardas de imutabilidade da migração 0002 continuam presentes no schema atual.
    triggers = await _scalars(
        migration_url,
        "SELECT t.tgname FROM pg_trigger t "
        "JOIN pg_class c ON c.oid = t.tgrelid "
        "JOIN pg_namespace n ON n.oid = c.relnamespace "
        "WHERE n.nspname = current_schema() "
        "AND NOT t.tgisinternal "
        "AND t.tgname = 'trg_audit_logs_append_only'",
    )
    assert triggers

    assert PHASE8_HEAD in _ok(migration_url, "current")
    # Paridade metadata x migrações: acusa índices, defaults ou tipos divergentes.
    check_output = _ok(migration_url, "check")
    assert "Cannot correctly sort tables" not in check_output
    links = await _scalars(
        migration_url,
        """
        SELECT pg_get_constraintdef(oid)
        FROM pg_constraint
        WHERE contype = 'f' AND convalidated
          AND (conrelid, confrelid) IN (
            ('device_samples'::regclass, 'custody_objects'::regclass),
            ('custody_objects'::regclass, 'device_samples'::regclass)
          )
        """,
    )
    assert sorted(links) == [
        "FOREIGN KEY (linked_device_sample_id) REFERENCES device_samples(id) ON DELETE SET NULL",
        "FOREIGN KEY (origin_custody_object_id) REFERENCES custody_objects(id) ON DELETE SET NULL",
    ]


async def test_downgrade_is_reversible(migration_url: str) -> None:
    _ok(migration_url, "upgrade", "head")
    _ok(migration_url, "downgrade", PRE_PHASE1)

    tables = await _tables(migration_url)
    assert not (
        (PHASE1_TABLES | PHASE2_TABLES | PHASE3_TABLES | PHASE4_TABLES | PHASE5_TABLES) & tables
    )
    assert {"users", "device_samples", "audit_logs"} <= tables
    counts = await _enum_counts(migration_url)
    assert not ((PHASE1_ENUMS | PHASE2_ENUMS | PHASE4_ENUMS | PHASE5_ENUMS) & set(counts))

    nullable = await _scalars(
        migration_url,
        "SELECT is_nullable FROM information_schema.columns "
        "WHERE table_schema = 'public' AND table_name = 'device_samples' "
        "AND column_name IN ('lot_number', 'serial_number') ORDER BY column_name",
    )
    assert nullable == ["NO", "NO"]

    _ok(migration_url, "upgrade", "head")  # reaplicável após reversão


async def test_additive_migration_preserves_legacy_rows(migration_url: str) -> None:
    _ok(migration_url, "upgrade", PRE_PHASE1)
    await _insert_legacy_sample(migration_url, serial="SN-1", lot="L-1")

    _ok(migration_url, "upgrade", "head")
    rows = await _scalars(
        migration_url,
        "SELECT serial_number FROM device_samples WHERE solicitation_id IS NULL "
        "AND origin_custody_object_id IS NULL",
    )
    assert rows == ["SN-1"]

    _ok(migration_url, "downgrade", PRE_PHASE1)
    assert await _scalars(migration_url, "SELECT serial_number FROM device_samples") == ["SN-1"]


async def test_downgrade_refuses_when_it_would_lose_data(migration_url: str) -> None:
    _ok(migration_url, "upgrade", "head")
    # Série/lote opcionais só passam a existir após a Fase 1.
    await _insert_legacy_sample(migration_url, serial=None, lot=None)

    result = _alembic(migration_url, "downgrade", PRE_PHASE1)
    assert result.returncode != 0
    assert "sem serial_number/lot_number" in result.stdout + result.stderr

    # A falha é transacional: nada foi desfeito pela metade.
    assert await _tables(migration_url) >= PHASE1_TABLES
    current = _ok(migration_url, "current")
    assert (
        PHASE1 in current
        or PHASE2 in current
        or PHASE3 in current
        or PHASE4 in current
        or PHASE5 in current
        or PHASE5_2 in current
        or PHASE5_3 in current
        or PHASE5_HEAD in current
        or PHASE6_1 in current
        or PHASE6_HEAD in current
        or PHASE7_HEAD in current
        or PHASE8_PREV in current
        or PHASE8_HEAD in current
    )


async def test_long_revision_preserves_version_history(migration_url: str) -> None:
    _ok(migration_url, "upgrade", PHASE8_PREV)
    assert await _scalars(migration_url, "SELECT version_num FROM alembic_version") == [PHASE8_PREV]
    _ok(migration_url, "upgrade", LONG_REVISION)
    assert await _scalars(migration_url, "SELECT version_num FROM alembic_version") == [LONG_REVISION]
    _ok(migration_url, "upgrade", "head")
    assert await _scalars(migration_url, "SELECT version_num FROM alembic_version") == [PHASE8_HEAD]
    _ok(migration_url, "upgrade", "head")
    _ok(migration_url, "downgrade", PHASE8_PREV)
    _ok(migration_url, "upgrade", "head")
    assert await _scalars(migration_url, "SELECT version_num FROM alembic_version") == [PHASE8_HEAD]


async def test_reconcile_legacy_report_guard(migration_url: str) -> None:
    _ok(migration_url, "upgrade", LONG_REVISION)
    engine = _engine(migration_url)
    try:
        async with engine.begin() as conn:
            definition = str(await conn.scalar(text(
                "SELECT pg_get_functiondef('lims_official_reports_guard()'::regprocedure)"
            )))
            assert "OLD.metadata" in definition
            await conn.execute(text(definition.replace("OLD.metadata", "OLD.attributes")
                                    .replace("NEW.metadata", "NEW.attributes")))
        _ok(migration_url, "upgrade", "head")
        async with engine.begin() as conn:
            definition = str(await conn.scalar(text(
                "SELECT pg_get_functiondef('lims_official_reports_guard()'::regprocedure)"
            )))
            assert "OLD.metadata" in definition
            assert "OLD.attributes" not in definition
            # Isolated probe exercises the actual migrated trigger function without
            # fabricating an official report or bypassing its foreign keys.
            await conn.execute(text(
                "CREATE TABLE report_guard_probe AS SELECT * FROM official_reports WITH NO DATA"
            ))
            await conn.execute(text(
                "CREATE TRIGGER probe_guard BEFORE UPDATE OR DELETE ON report_guard_probe "
                "FOR EACH ROW EXECUTE FUNCTION lims_official_reports_guard()"
            ))
            await conn.execute(text("INSERT INTO report_guard_probe (metadata) VALUES ('{}')"))
            await conn.execute(text("UPDATE report_guard_probe SET metadata = metadata"))
            with pytest.raises(DBAPIError) as exc:
                async with conn.begin_nested():
                    await conn.execute(text(
                        """UPDATE report_guard_probe SET metadata = '{"changed": true}'"""
                    ))
            assert "Campos de laudo oficial sao imutaveis" in str(exc.value)
            assert getattr(exc.value.orig, "sqlstate", None) == "42501"
        _ok(migration_url, "downgrade", LONG_REVISION)
        assert "OLD.metadata" in str((await _scalars(
            migration_url,
            "SELECT pg_get_functiondef('lims_official_reports_guard()'::regprocedure)",
        ))[0])
    finally:
        await engine.dispose()


@pytest.mark.parametrize("legacy_revision", [PHASE8_PREV, LONG_REVISION])
async def test_r23_preserves_legacy_sample_and_user(migration_url: str, legacy_revision: str) -> None:
    """Preserve synthetic rows across the final migration boundary and reapplication."""
    _ok(migration_url, "upgrade", legacy_revision)
    await _insert_legacy_sample(migration_url, serial="R23-SYNTHETIC", lot="R23-LOT")
    query = (
        "SELECT row_to_json(s)::text FROM device_samples s "
        "WHERE serial_number = 'R23-SYNTHETIC'"
    )
    users_query = (
        "SELECT row_to_json(u)::text FROM users u JOIN device_samples s "
        "ON s.received_by_id = u.id WHERE s.serial_number = 'R23-SYNTHETIC'"
    )
    before = await _scalars(migration_url, query)
    users_before = await _scalars(migration_url, users_query)
    assert len(before) == len(users_before) == 1
    for _ in range(2):
        _ok(migration_url, "upgrade", "head")
        assert await _scalars(migration_url, query) == before
        assert await _scalars(migration_url, users_query) == users_before
        assert await _scalars(migration_url, "SELECT version_num FROM alembic_version") == [
            PHASE8_HEAD
        ]
