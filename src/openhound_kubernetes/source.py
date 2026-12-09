import dlt
from dlt.extract.resource import DltResource
from kubernetes.dynamic import DynamicClient

from .auth import KubernetesCredentials, create_api_client
from .main import app
from .resources import cluster, configuration, discovery, rbac, storage, workloads
from .source_context import SourceContext


@app.source(name="kubernetes", max_table_nesting=0)
def source(
    kube_config: str = "~/.kube/config",
    cluster_name: str = dlt.config.value,
    *,
    credentials: KubernetesCredentials | None = dlt.secrets.value,
) -> tuple[DltResource, ...]:
    """Compose Kubernetes collection resources with explicit or legacy authentication.

    Args:
        kube_config: Legacy kubeconfig path, used when credentials are omitted.
        cluster_name: Cluster name for graph identity and labeling.
        credentials: Explicit kubeconfig or in-cluster authentication settings.
    """
    api_client = create_api_client(credentials, kube_config)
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


# @dlt.source(name="kubernetes_opengraph_eks")
# def kubernetes_eks_opengraph(
#     *,
#     cluster: str,
#     lookup: K8SLookup,
# ):
#     """DLT source, emits OpenGraph graphs for EKS virtual cluster roles.

#     Args:
#         cluster (str): Cluster name for context and labeling.
#         lookup (K8SLookup): Lookup helper for node/edge enrichment.
#     """

#     def build_graph(model_cls, resource: dict) -> Graph:
#         resource_model = model_cls(**resource)
#         resource_model._cluster = cluster
#         resource_model._lookup = lookup
#         node = resource_model.as_node

#         entries = GraphEntries(
#             nodes=[node],
#             edges=[edge for edge in node.edges if edge],
#         )
#         return Graph(graph=entries)

#     @app.resource(name="eks_virtual_cluster_roles", columns=Graph)
#     def eks_cluster_roles():
#         """DLT resource, emits virtual EKS cluster role graphs.

#         Yields:
#             Graph: OpenGraph graph for the virtual cluster role.
#         """

#         virtual_admin = EKSVirtualClusterAdminRole()
#         print(virtual_admin.model_dump())

#         yield build_graph(ClusterRole, virtual_admin.model_dump())

#     return eks_cluster_roles
