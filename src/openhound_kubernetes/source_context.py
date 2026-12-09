from dataclasses import dataclass

from kubernetes import client
from kubernetes.dynamic import DynamicClient


@dataclass
class SourceContext:
    cluster: str | None
    dyn_client: DynamicClient
    api_client: client.ApiClient
