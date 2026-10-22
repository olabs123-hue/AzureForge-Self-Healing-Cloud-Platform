"""Kubernetes deployment adapter; needs namespaced patch/get permissions."""
import time

class KubernetesAdapter:
    def __init__(self, namespace='azurescale', timeout=45):
        from kubernetes import client, config
        try:
            config.load_incluster_config()
        except config.ConfigException:
            config.load_kube_config()
        self.apps = client.AppsV1Api()
        self.namespace = namespace
        self.timeout = timeout

    def get_replicas(self, service):
        return self.apps.read_namespaced_deployment_scale(service, self.namespace).spec.replicas

    def scale(self, service, replicas):
        self.apps.patch_namespaced_deployment_scale(service, self.namespace, {'spec': {'replicas': replicas}})

    def verify(self, service, replicas):
        end = time.monotonic() + self.timeout
        while time.monotonic() < end:
            deployment = self.apps.read_namespaced_deployment(service, self.namespace)
            if (deployment.status.ready_replicas or 0) >= replicas:
                return True
            time.sleep(2)
        return False
