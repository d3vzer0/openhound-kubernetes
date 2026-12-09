from dlt.extract.resource import DltResource
from kubernetes import client

from openhound_kubernetes.main import app
from openhound_kubernetes.models import ConfigMap, Secret
from openhound_kubernetes.source_context import SourceContext


@app.resource(columns=ConfigMap, name="config_maps", parallelized=True)
def config_maps(ctx: SourceContext):
    """DLT resource, fetches sanitized ConfigMap metadata and keys without values."""
    v1 = client.CoreV1Api(ctx.api_client)
    config_maps_data = v1.list_config_map_for_all_namespaces()
    for config_map in config_maps_data.items:
        metadata = config_map.metadata.to_dict()
        yield {
            "metadata": {
                "name": metadata.get("name"),
                "uid": metadata.get("uid"),
                "namespace": metadata.get("namespace"),
                "creation_timestamp": metadata.get("creation_timestamp"),
                "labels": metadata.get("labels"),
            },
            "kind": config_map.kind,
            "data_keys": list(config_map.data.keys()) if config_map.data else None,
            "binary_data_keys": list(config_map.binary_data.keys())
            if config_map.binary_data
            else None,
            "immutable": config_map.immutable,
        }


@app.resource(name="secrets", columns=Secret, parallelized=True)
def secrets(ctx: SourceContext):
    """DLT resource, fetches sanitized Secret metadata without secret contents.

    Yields:
        (Secret): Secret metadata records.
    """
    v1 = client.CoreV1Api(ctx.api_client)
    secrets_data = v1.list_secret_for_all_namespaces()
    for secret in secrets_data.items:
        metadata = secret.metadata.to_dict()
        yield {
            "metadata": {
                "name": metadata.get("name"),
                "uid": metadata.get("uid"),
                "namespace": metadata.get("namespace"),
                "creation_timestamp": metadata.get("creation_timestamp"),
                "labels": metadata.get("labels"),
            },
            "kind": secret.kind,
            "type": secret.type,
            "immutable": secret.immutable,
        }


def all_resources(ctx: SourceContext) -> tuple[DltResource, ...]:
    return config_maps(ctx), secrets(ctx)
