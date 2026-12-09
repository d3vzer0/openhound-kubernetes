from typing import Literal

from dlt.common.configuration import configspec
from dlt.common.configuration.specs import CredentialsConfiguration
from kubernetes import client, config
from urllib3.util.retry import Retry


@configspec
class KubernetesKubeconfigCredentials(CredentialsConfiguration):
    """Authenticate using a kubeconfig file and its configured auth providers."""

    auth: Literal["kubeconfig"] = "kubeconfig"
    kube_config: str = "~/.kube/config"

    @property
    def api_client(self) -> client.ApiClient:
        configuration = client.Configuration()
        config.load_kube_config(self.kube_config, client_configuration=configuration)
        return _api_client(configuration)


@configspec
class KubernetesInClusterCredentials(CredentialsConfiguration):
    """Authenticate using the pod's mounted service-account credentials."""

    auth: Literal["in_cluster"] = "in_cluster"

    @property
    def api_client(self) -> client.ApiClient:
        configuration = client.Configuration()
        config.load_incluster_config(client_configuration=configuration)
        return _api_client(configuration)


def _api_client(configuration: client.Configuration) -> client.ApiClient:
    """Apply the common retry policy without changing SDK global defaults."""
    configuration.retries = Retry(
        total=10,
        backoff_factor=2,
        respect_retry_after_header=True,
        status_forcelist=[429],
    )
    return client.ApiClient(configuration=configuration)
