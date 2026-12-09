import dlt
from dlt.extract.resource import DltResource
from kubernetes.dynamic import DynamicClient

from .auth import KubernetesInClusterCredentials, KubernetesKubeconfigCredentials
from .main import app
from .resources import cluster, configuration, discovery, rbac, storage, workloads
from .source_context import SourceContext


@app.source(name="kubernetes", max_table_nesting=0)
def source(
    cluster_name: str = dlt.config.value,
    *,
    credentials: KubernetesKubeconfigCredentials
    | KubernetesInClusterCredentials = dlt.secrets.value,
) -> tuple[DltResource, ...]:
    """Compose Kubernetes collection resources using the resolved credentials.

    Args:
        cluster_name: Cluster name for graph identity and labeling.
        credentials: Explicit kubeconfig or in-cluster authentication settings.
    """
    api_client = credentials.api_client
    ctx = SourceContext(
        cluster=cluster_name,
        api_client=api_client,
        dyn_client=DynamicClient(api_client),
    )
    pods_resource = workloads.pods(ctx)
    return (
        *cluster.all_resources(ctx),
        *workloads.all_resources(pods_resource, ctx),
        *rbac.all_resources(ctx),
        *configuration.all_resources(ctx),
        *storage.all_resources(pods_resource, ctx),
        *discovery.all_resources(ctx),
    )
