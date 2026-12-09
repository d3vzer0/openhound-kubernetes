from dlt.extract.resource import DltResource
from kubernetes import client

from openhound_kubernetes.main import app
from openhound_kubernetes.models import PersistentVolume, PersistentVolumeClaim, Volume
from openhound_kubernetes.source_context import SourceContext


@app.resource(
    columns=PersistentVolumeClaim, name="persistent_volume_claims", parallelized=True
)
def persistent_volume_claims(ctx: SourceContext):
    """DLT resource, fetches PersistentVolumeClaims."""
    v1 = client.CoreV1Api(ctx.api_client)
    claims = v1.list_persistent_volume_claim_for_all_namespaces()
    for claim in claims.items:
        yield claim.to_dict()


@app.resource(columns=PersistentVolume, name="persistent_volumes", parallelized=True)
def persistent_volumes(ctx: SourceContext):
    """DLT resource, fetches PersistentVolumes."""
    v1 = client.CoreV1Api(ctx.api_client)
    volumes_data = v1.list_persistent_volume()
    for volume in volumes_data.items:
        yield volume.to_dict()


@app.transformer(columns=Volume, name="cust_volumes")
def volumes(pod: dict):
    """DLT transformer, extracts hostPath volumes from pod specs.

    Args:
        pod (dict): Pod record from the pods resource.
    Yields:
        (Volume): HostPath volume records with node and path.
    """
    volumes = pod["spec"]["volumes"]
    if volumes:
        node_name = pod["spec"].get("node_name")
        if not node_name:
            return
        for volume in volumes:
            host_path = volume.get("host_path")
            if not host_path:
                continue
            path = host_path.get("path")
            yield {"node_name": node_name, "path": path}


def all_resources(
    pods_resource: DltResource, ctx: SourceContext
) -> tuple[DltResource, ...]:
    return (
        persistent_volume_claims(ctx),
        persistent_volumes(ctx),
        pods_resource | volumes,
    )
