from dlt.extract.resource import DltResource
from kubernetes import client

from openhound_kubernetes.main import app
from openhound_kubernetes.models import Cluster, KubeNode, Namespace
from openhound_kubernetes.source_context import SourceContext


@app.resource(columns=Cluster, name="clusters")
def clusters(ctx: SourceContext):
    """DLT resource, emits a single cluster record.

    Yields:
        (Cluster): Cluster name record.
    """
    yield {"name": ctx.cluster}


@app.resource(columns=KubeNode, name="nodes", parallelized=True)
def nodes(ctx: SourceContext):
    """DLT resource, fetches Kubernetes nodes via CoreV1Api list_node.

    Yields:
        (KubeNode): Node records.
    """
    v1 = client.CoreV1Api(ctx.api_client)
    nodes = v1.list_node()
    for node in nodes.items:
        yield node.to_dict()


@app.resource(columns=Namespace, name="namespaces", parallelized=True)
def namespaces(ctx: SourceContext):
    """DLT resource, fetches Kubernetes namespaces via CoreV1Api list_namespace.

    Yields:
        (Namespace): Namespace records.
    """
    v1 = client.CoreV1Api(ctx.api_client)
    namespaces = v1.list_namespace()
    for ns in namespaces.items:
        yield ns.to_dict()


def all_resources(ctx: SourceContext) -> tuple[DltResource, ...]:
    return clusters(ctx), nodes(ctx), namespaces(ctx)
