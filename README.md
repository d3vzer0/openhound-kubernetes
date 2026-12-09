## About

OpenHound is a standardized framework for building OpenGraph collectors and converters. Built
on [DLT](https://dlthub.com/docs/intro) (Data Load Tool) and [Typer](https://typer.tiangolo.com/), it provides a
consistent workflow for collecting, processing, and converting data from any source into BloodHound-compatible graphs.
The OpenHound-kubernetes extension collects kubernetes cluster resources and transforms these into usable nodes and
edges for BloodHound. The Kubernetes collector is under active development, use at your own risk.

[![Python Version](https://img.shields.io/badge/Python-3.13-brightgreen.svg)](#about)
[![Tests](https://github.com/SpecterOps/openhound-kubernetes/workflows/Run%20tests/badge.svg)](https://github.com/SpecterOps/openhound-kubernetes/actions/workflows/tests.yml)

## Getting Started

Follow the OpenHound docs to get started:

- [Getting started](https://didactic-adventure-wrzl3gr.pages.github.io/getting-started/)
- [CLI reference](https://didactic-adventure-wrzl3gr.pages.github.io/cli)

## Authentication

Set a stable cluster name in `.dlt/config.toml`. Keep the same name when preprocessing and converting a collection so
graph identities remain consistent:

```toml
[sources.source.kubernetes]
cluster_name = "my-cluster"
```

Choose an explicit authentication mode in `.dlt/secrets.toml`:

### Kubeconfig

```toml
[sources.source.kubernetes.credentials]
auth = "kubeconfig"
kube_config = "~/.kube/config"
```

The path defaults to `~/.kube/config`. Authentication providers configured in kubeconfig, including exec plugins, are
handled by the Kubernetes SDK. This mode uses kubeconfig even when running inside a pod.

### In-cluster service account

```toml
[sources.source.kubernetes.credentials]
auth = "in_cluster"
```

Uses the pod's mounted service-account token and CA certificate. It does not fall back to kubeconfig if in-cluster
configuration fails. Neither explicit mode falls back to the other on authentication errors.

Environment variables can provide the same configuration:

```bash
export SOURCES__SOURCE__KUBERNETES__CLUSTER_NAME=my-cluster
export SOURCES__SOURCE__KUBERNETES__CREDENTIALS__AUTH=kubeconfig
export SOURCES__SOURCE__KUBERNETES__CREDENTIALS__KUBE_CONFIG=~/.kube/config
```

## Collection structure

`src/openhound_kubernetes/source.py` composes resources from category modules under `resources/`. Each category exposes
an `all_resources()` builder:

| Module             | Collection responsibility                                                    |
|--------------------|------------------------------------------------------------------------------|
| `cluster.py`       | Cluster identity, nodes, namespaces                                          |
| `workloads.py`     | Pods, deployments, replica sets, stateful sets, daemon sets, jobs, cron jobs |
| `rbac.py`          | Roles, bindings, service accounts, derived users and groups                  |
| `configuration.py` | Sanitized ConfigMaps and Secrets, without values                             |
| `storage.py`       | Persistent volumes, claims, derived pod hostPath volumes                     |
| `discovery.py`     | API resource definitions, API groups, unmapped resources                     |

These are internal code categories, not collection filters. Resource/table names, models, and transformer parent
relationships are unchanged.

## Preprocessing and conversion

Run preprocessing after collection and before conversion: RBAC conversion uses the resulting DuckDB lookup tables. The
existing OpenHound collect → preprocess → convert workflow is unchanged.

`transforms.py` executes the SQL files declared in `SQL_TRANSFORMS_FILES` under
`src/openhound_kubernetes/sql/`: initialize `resources_with_definitions`, then apply its insert/join template to each
existing input table in the fixed allowlist. This supports partial datasets and preserves duplicate and unmatched
resources. Missing definitions produce an empty lookup output, and repeated preprocessing resets rather than appends to
previous output. SQL templates use internal `__SCHEMA__` and `__RESOURCE_TABLE__` placeholders.
