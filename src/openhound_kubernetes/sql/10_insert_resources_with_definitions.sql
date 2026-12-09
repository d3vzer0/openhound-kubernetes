-- Run once per existing, allowlisted resource table, preserving duplicates and
-- resources without a matching definition (the original UNION ALL + LEFT JOIN).
INSERT INTO __SCHEMA__.resources_with_definitions
SELECT
    resource.metadata->>'name' AS name,
    resource.metadata->>'namespace' AS namespace,
    resource.kind AS kind,
    resource_defs.singular_name AS singular_name,
    resource_defs.name AS definition
FROM __SCHEMA__.__RESOURCE_TABLE__ AS resource
LEFT JOIN __SCHEMA__.resource_definitions AS resource_defs
    ON resource.kind = resource_defs.kind;
