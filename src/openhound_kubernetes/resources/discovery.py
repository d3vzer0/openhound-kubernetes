from dlt.extract.resource import DltResource

from openhound_kubernetes.main import app
from openhound_kubernetes.models import (
    ClusterRole,
    ClusterRoleBinding,
    ConfigMap,
    CronJob,
    DaemonSet,
    Deployment,
    Generic,
    Group,
    Job,
    KubeNode,
    Namespace,
    PersistentVolume,
    PersistentVolumeClaim,
    Pod,
    ReplicaSet,
    ResourceDefinition,
    ResourceGroup,
    Role,
    RoleBinding,
    Secret,
    ServiceAccount,
    StatefulSet,
    User,
)
from openhound_kubernetes.source_context import SourceContext

IDENTITY_MAPPING = {"User": User, "Group": Group}
RESOURCE_TYPES = {
    "Pod": Pod,
    "ConfigMap": ConfigMap,
    "CronJob": CronJob,
    "Job": Job,
    "PersistentVolume": PersistentVolume,
    "PersistentVolumeClaim": PersistentVolumeClaim,
    "ServiceAccount": ServiceAccount,
    "Role": Role,
    "Node": KubeNode,
    "Namespace": Namespace,
    "RoleBinding": RoleBinding,
    "Secret": Secret,
    "ClusterRole": ClusterRole,
    "ClusterRoleBinding": ClusterRoleBinding,
    "ReplicaSet": ReplicaSet,
    "DaemonSet": DaemonSet,
    "StatefulSet": StatefulSet,
    "Deployment": Deployment,
    # "Service": ServiceNode
}


@app.resource(
    columns=ResourceDefinition, name="resource_definitions", parallelized=True
)
def resource_definitions(ctx: SourceContext):
    """DLT resource, discovers API resource definitions via the dynamic client.

    Yields:
        (ResourceDefinition): Resource definition records.
    """
    discovered_resources = ctx.dyn_client.resources.search()
    for resource in discovered_resources:
        if not resource.kind.endswith("List"):
            yield resource.to_dict()


@app.transformer(name="cust_api_groups", columns=ResourceGroup)
def api_groups(item):
    """DLT transformer, extracts API groups from resource definitions.

    Args:
        item (dict): Resource definition record.
    Yields:
        (ResourceGroup): API group records.
    """
    if item["group"]:
        yield {"name": item["group"], "api_version": item["api_version"]}


@app.transformer(name="unmapped", columns=Generic, parallelized=True)
def unmapped_resources(resource: dict, ctx: SourceContext):
    """DLT transformer, fetches resources for kinds not mapped to explicit models.

    Args:
        resource (dict): Resource definition record.
    Yields:
        (Generic): Raw resource records for unmapped kinds.
    """
    resource_filter = (
        resource["kind"] not in RESOURCE_TYPES and "list" in resource["verbs"]
    )
    if resource_filter:
        resource_client = ctx.dyn_client.resources.get(
            api_version=resource["api_version"], kind=resource["kind"]
        )
        items = resource_client.get()
        for item in items.items:
            yield item.to_dict()


def all_resources(ctx: SourceContext) -> tuple[DltResource, ...]:
    rd_resource = resource_definitions(ctx)
    return (
        rd_resource,
        rd_resource | api_groups,
        rd_resource | unmapped_resources(ctx),
    )
