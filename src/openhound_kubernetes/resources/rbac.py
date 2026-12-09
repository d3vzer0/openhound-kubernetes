from dlt.extract.resource import DltResource
from kubernetes import client

from openhound_kubernetes.main import app
from openhound_kubernetes.models import (
    ClusterRole,
    ClusterRoleBinding,
    Group,
    Role,
    RoleBinding,
    ServiceAccount,
    User,
)
from openhound_kubernetes.source_context import SourceContext


@app.resource(columns=Role, name="roles", parallelized=True)
def roles(ctx: SourceContext):
    """DLT resource, fetches Roles via RbacAuthorizationV1Api list_role_for_all_namespaces.

    Yields:
        (Role): Role records.
    """
    v1 = client.RbacAuthorizationV1Api(ctx.api_client)
    roles = v1.list_role_for_all_namespaces()
    for role in roles.items:
        yield role.to_dict()


@app.resource(columns=RoleBinding, name="role_bindings", parallelized=True)
def role_bindings(ctx: SourceContext):
    """DLT resource, fetches RoleBindings via RbacAuthorizationV1Api list_role_binding_for_all_namespaces.

    Yields:
        (RoleBinding): RoleBinding records.
    """
    v1 = client.RbacAuthorizationV1Api(ctx.api_client)
    rolebs = v1.list_role_binding_for_all_namespaces()
    for roleb in rolebs.items:
        yield roleb.to_dict()


@app.transformer(name="cust_users", columns=User)
def users_role(role_binding):
    """DLT transformer, extracts User subjects from RoleBindings.

    Args:
        role_binding (dict): RoleBinding record.
    Yields:
        (User): User subject records.
    """
    for subject in role_binding["subjects"]:
        if subject["kind"] == "User":
            yield subject


@app.transformer(name="cust_groups", columns=Group)
def groups_role(role_binding):
    """DLT transformer, extracts Group subjects from RoleBindings.

    Args:
        role_binding (dict): RoleBinding record.
    Yields:
        (Group): Group subject records.
    """
    for subject in role_binding["subjects"]:
        if subject["kind"] == "Group":
            yield subject


@app.resource(columns=ClusterRole, name="cluster_roles", parallelized=True)
def cluster_roles(ctx: SourceContext):
    """DLT resource, fetches ClusterRoles via RbacAuthorizationV1Api list_cluster_role.

    Yields:
        (ClusterRole): ClusterRole records.
    """
    v1 = client.RbacAuthorizationV1Api(ctx.api_client)
    roles = v1.list_cluster_role()
    for role in roles.items:
        yield role.to_dict()


@app.resource(
    columns=ClusterRoleBinding,
    name="cluster_role_bindings",
    parallelized=True,
)
def cluster_role_bindings(ctx: SourceContext):
    """DLT resource, fetches ClusterRoleBindings via RbacAuthorizationV1Api list_cluster_role_binding.

    Yields:
        (ClusterRoleBinding): ClusterRoleBinding records.
    """
    v1 = client.RbacAuthorizationV1Api(ctx.api_client)
    rolebs = v1.list_cluster_role_binding()
    for roleb in rolebs.items:
        yield roleb.to_dict()


@app.transformer(name="cust_users_clusters", columns=User)
def users_cluster_role(role_binding):
    """DLT transformer, extracts User subjects from ClusterRoleBindings.

    Args:
        role_binding (dict): ClusterRoleBinding record.
    Yields:
        dict: (User) subject records.
    """
    for subject in role_binding["subjects"]:
        if subject["kind"] == "User":
            yield subject


@app.transformer(name="cust_groups_clusters", columns=Group)
def groups_cluster_role(role_binding):
    """DLT transformer, extracts Group subjects from ClusterRoleBindings.

    Args:
        role_binding (dict): ClusterRoleBinding record.
    Yields:
        (Group): Group subject records.
    """
    for subject in role_binding["subjects"]:
        if subject["kind"] == "Group":
            yield subject


@app.resource(columns=ServiceAccount, name="service_accounts", parallelized=True)
def service_accounts(ctx: SourceContext):
    """DLT resource, fetches ServiceAccounts via CoreV1Api list_service_account_for_all_namespaces.

    Yields:
        (ServiceAccount): ServiceAccount records.
    """
    v1 = client.CoreV1Api(ctx.api_client)
    service_accounts = v1.list_service_account_for_all_namespaces()
    for service_account in service_accounts.items:
        yield service_account.to_dict()


def all_resources(ctx: SourceContext) -> tuple[DltResource, ...]:
    rb_resource = role_bindings(ctx)
    crb_resource = cluster_role_bindings(ctx)
    return (
        service_accounts(ctx),
        roles(ctx),
        rb_resource,
        rb_resource | users_role,
        rb_resource | groups_role,
        cluster_roles(ctx),
        crb_resource,
        crb_resource | users_cluster_role,
        crb_resource | groups_cluster_role,
    )
