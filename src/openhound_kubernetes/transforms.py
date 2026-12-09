from pathlib import Path

import duckdb

SQL_TRANSFORMS_PATH = Path(__file__).parent / "sql"
SQL_TRANSFORMS_FILES = (
    "00_initialize_resources_with_definitions.sql",
    "10_insert_resources_with_definitions.sql",
)
SCHEMA_PLACEHOLDER = "__SCHEMA__"
RESOURCE_TABLE_PLACEHOLDER = "__RESOURCE_TABLE__"

RESOURCE_TABLES = (
    "pods",
    "config_maps",
    "cron_jobs",
    "jobs",
    "persistent_volume_claims",
    "persistent_volumes",
    "roles",
    "role_bindings",
    "nodes",
    "namespaces",
    "deployments",
    "replicasets",
    "statefulsets",
    "daemonsets",
    "secrets",
    "cluster_roles",
    "cluster_role_bindings",
    "service_accounts",
)


def create_resources_with_definitions(
    con: duckdb.DuckDBPyConnection, schema: str = "kubernetes"
) -> None:
    """Initialize lookup output, then join only the raw tables that materialized.

    Schema is supplied internally by preprocessing; resource table identifiers
    come exclusively from the fixed allowlist above, never collected records.
    """
    initialize_sql, insert_sql = (
        (SQL_TRANSFORMS_PATH / filename).read_text().replace(SCHEMA_PLACEHOLDER, schema)
        for filename in SQL_TRANSFORMS_FILES
    )
    con.execute(initialize_sql)
    existing_tables = {
        row[0]
        for row in con.execute(
            """
            SELECT table_name
            FROM information_schema.tables
            WHERE table_schema = ?
            """,
            [schema],
        ).fetchall()
    }
    if "resource_definitions" not in existing_tables:
        return

    for table_name in RESOURCE_TABLES:
        if table_name in existing_tables:
            con.execute(insert_sql.replace(RESOURCE_TABLE_PLACEHOLDER, table_name))


def transforms(con: duckdb.DuckDBPyConnection, schema: str = "kubernetes") -> None:
    """Apply Kubernetes preprocessing SQL in its declared order."""
    create_resources_with_definitions(con, schema)
