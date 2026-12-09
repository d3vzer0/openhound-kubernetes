-- Reset lookup output, including when no input tables materialized.
CREATE OR REPLACE TABLE __SCHEMA__.resources_with_definitions (
    name VARCHAR,
    namespace VARCHAR,
    kind VARCHAR,
    singular_name VARCHAR,
    definition VARCHAR
);
