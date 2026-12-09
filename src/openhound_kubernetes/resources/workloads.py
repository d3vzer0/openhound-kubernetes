from dlt.extract.resource import DltResource
from kubernetes import client

from openhound_kubernetes.main import app
from openhound_kubernetes.models import (
    CronJob,
    DaemonSet,
    Deployment,
    Job,
    Pod,
    ReplicaSet,
    StatefulSet,
)
from openhound_kubernetes.source_context import SourceContext


@app.resource(columns=DaemonSet, name="daemonsets", parallelized=True)
def daemonsets(ctx: SourceContext):
    """DLT resource, fetches DaemonSets via AppsV1Api list_daemon_set_for_all_namespaces.

    Yields:
        (DaemonSet): DaemonSet records.
    """
    v1 = client.AppsV1Api(ctx.api_client)
    daemonsets = v1.list_daemon_set_for_all_namespaces()
    for daemonset in daemonsets.items:
        yield daemonset.to_dict()


@app.resource(columns=StatefulSet, name="statefulsets", parallelized=True)
def statefulsets(ctx: SourceContext):
    """DLT resource, fetches StatefulSets via AppsV1Api list_stateful_set_for_all_namespaces.

    Yields:
        (StatefulSet): StatefulSet records.
    """
    v1 = client.AppsV1Api(ctx.api_client)
    statefulsets = v1.list_stateful_set_for_all_namespaces()
    for replica in statefulsets.items:
        yield replica.to_dict()


@app.resource(columns=ReplicaSet, name="replicasets", parallelized=True)
def replicasets(ctx: SourceContext):
    """DLT resource, fetches ReplicaSets via AppsV1Api list_replica_set_for_all_namespaces.

    Yields:
        (ReplicaSet): ReplicaSet records.
    """
    v1 = client.AppsV1Api(ctx.api_client)
    replicasets = v1.list_replica_set_for_all_namespaces()
    for replica in replicasets.items:
        yield replica.to_dict()


@app.resource(columns=Deployment, name="deployments", parallelized=True)
def deployments(ctx: SourceContext):
    """DLT resource, fetches Deployments via AppsV1Api list_deployment_for_all_namespaces.

    Yields:
        (Deployment): Deployment records.
    """
    v1 = client.AppsV1Api(ctx.api_client)
    deployments = v1.list_deployment_for_all_namespaces()
    for deployment in deployments.items:
        yield deployment.to_dict()


@app.resource(columns=Pod, name="pods", parallelized=True)
def pods(ctx: SourceContext):
    """DLT resource, fetches Pods via CoreV1Api list_pod_for_all_namespaces.

    Yields:
        (Pod): Pod records.
    """
    v1 = client.CoreV1Api(ctx.api_client)
    pods = v1.list_pod_for_all_namespaces()
    for pod in pods.items:
        yield pod.to_dict()


@app.resource(columns=Job, name="jobs", parallelized=True)
def jobs(ctx: SourceContext):
    """DLT resource, fetches Jobs via BatchV1Api list_job_for_all_namespaces."""
    v1 = client.BatchV1Api(ctx.api_client)
    jobs_data = v1.list_job_for_all_namespaces()
    for job in jobs_data.items:
        yield job.to_dict()


@app.resource(columns=CronJob, name="cron_jobs", parallelized=True)
def cron_jobs(ctx: SourceContext):
    """DLT resource, fetches CronJobs via BatchV1Api list_cron_job_for_all_namespaces."""
    v1 = client.BatchV1Api(ctx.api_client)
    cron_jobs_data = v1.list_cron_job_for_all_namespaces()
    for cron_job in cron_jobs_data.items:
        yield cron_job.to_dict()


def all_resources(
    pods_resource: DltResource, ctx: SourceContext
) -> tuple[DltResource, ...]:
    return (
        pods_resource,
        deployments(ctx),
        replicasets(ctx),
        statefulsets(ctx),
        daemonsets(ctx),
        jobs(ctx),
        cron_jobs(ctx),
    )
