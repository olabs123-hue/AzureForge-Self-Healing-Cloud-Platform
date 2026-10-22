"""Poll Prometheus and evaluate an allowlisted deployment; default dry-run."""
import json
import logging
import os
import time
import urllib.parse
import urllib.request
from .engine import Controller, Settings
from .policy import Incident

logging.basicConfig(level=logging.INFO)
LOG = logging.getLogger(__name__)

def query(prometheus_url, expression):
    url = prometheus_url.rstrip("/") + "/api/v1/query?" + urllib.parse.urlencode({"query": expression})
    with urllib.request.urlopen(url, timeout=5) as response:
        payload = json.load(response)
    if payload.get("status") != "success":
        raise ValueError("Prometheus query failed")
    values = payload.get("data", {}).get("result", [])
    return float(values[0]["value"][1]) if values else 0.0

def main():
    enabled = os.getenv("AZURESCALE_EXECUTE", "false").lower() == "true"
    settings = Settings(execute=enabled)
    kube = None
    if enabled:
        from kubernetes import client, config
        try:
            config.load_incluster_config()
        except config.ConfigException:
            config.load_kube_config()
        kube = client.AppsV1Api()
    controller = Controller(settings, kube)
    endpoint = os.getenv("PROMETHEUS_URL", "http://prometheus:9090")
    while True:
        try:
            total = query(endpoint, "sum(rate(azurescale_http_requests_total[2m]))")
            errors = query(endpoint, "sum(rate(azurescale_http_errors_total[2m]))")
            rate = min(1.0, errors / total) if total > 0 else 0.0
            # In execute mode read live replica state, never trust env counts.
            if enabled:
                scale = kube.read_namespaced_deployment_scale("azurescale-api", settings.namespace)
                status = kube.read_namespaced_deployment_status("azurescale-api", settings.namespace)
                desired = scale.spec.replicas
                healthy = status.status.ready_replicas or 0
            else:
                desired, healthy = 2, 2
            result = controller.evaluate("azurescale-api", Incident("azurescale-api", rate, healthy, desired))
            LOG.info("decision=%s", json.dumps(result))
        except Exception:
            LOG.exception("monitor iteration failed")
        time.sleep(15)

if __name__ == "__main__":
    main()
