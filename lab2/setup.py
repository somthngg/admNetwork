"""Configure the local Nextcloud lab after the containers are ready."""

import base64
import json
import os
from getpass import getpass
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
TEMPLATE = "Test ping template"


def request(url, data=None, headers=None):
    body = json.dumps(data).encode() if data is not None else None
    req = Request(url, body, {"Content-Type": "application/json", **(headers or {})})
    with urlopen(req, timeout=30) as response:
        return json.load(response)


def zabbix(method, token=None, **params):
    payload = {"jsonrpc": "2.0", "method": method, "params": params, "id": 1}
    if token:
        payload["auth"] = token
    result = request("http://127.0.0.1:8082/api_jsonrpc.php", payload)
    if "error" in result:
        raise RuntimeError(result["error"])
    return result["result"]


def configure_host(token):
    if zabbix("host.get", token, filter={"host": ["nextcloud"]}):
        return
    query = {"host": [TEMPLATE]}
    if not zabbix("template.get", token, filter=query):
        zabbix(
            "configuration.import", token, format="yaml",
            source=(ROOT / "template.yml").read_text(encoding="utf-8"),
            rules={key: {"createMissing": True} for key in
                   ("templates", "template_groups", "items", "triggers")},
        )
    groups = zabbix("hostgroup.get", token, filter={"name": ["Applications"]})
    if groups:
        group_id = groups[0]["groupid"]
    else:
        group_id = zabbix("hostgroup.create", token, name="Applications")["groupids"][0]
    template_id = zabbix("template.get", token, filter=query)[0]["templateid"]
    zabbix("host.create", token, host="nextcloud",
           groups=[{"groupid": group_id}], templates=[{"templateid": template_id}])


def configure_grafana(password, zabbix_password):
    auth = base64.b64encode(f"admin:{password}".encode()).decode()

    def grafana(path, data=None):
        return request("http://127.0.0.1:3000/api/" + path, data,
                       {"Authorization": "Basic " + auth})

    grafana("plugins/alexanderzobnin-zabbix-app/settings", {"enabled": True})
    sources = {s["name"]: s["uid"] for s in grafana("datasources")}
    if "Zabbix" not in sources:
        grafana("datasources", {
            "name": "Zabbix", "uid": "zbxlab",
            "type": "alexanderzobnin-zabbix-datasource", "access": "proxy",
            "url": "http://zabbix-front:8080/api_jsonrpc.php",
            "jsonData": {"username": "Admin", "authType": "userLogin"},
            "secureJsonData": {"password": zabbix_password},
        })
        sources["Zabbix"] = "zbxlab"

    for filename, source in [("nc-state", "Zabbix"), ("nc-logs", "Loki")]:
        path = ROOT / "dashboards" / (filename + ".json")
        dashboard = json.loads(path.read_text(encoding="utf-8"))
        for panel in dashboard["panels"]:
            panel["datasource"]["uid"] = sources[source]
            for target in panel["targets"]:
                target["datasource"]["uid"] = sources[source]
        result = grafana("dashboards/db", {"dashboard": dashboard, "overwrite": True})
        print("http://localhost:3000" + result["url"])


if __name__ == "__main__":
    grafana_pw = os.getenv("GRAFANA_PASSWORD") or getpass("Grafana (admin): ")
    zabbix_pw = os.getenv("ZABBIX_PASSWORD") or getpass("Zabbix (Admin): ")
    session = zabbix("user.login", username="Admin", password=zabbix_pw)
    try:
        configure_host(session)
    finally:
        zabbix("user.logout", session)
    configure_grafana(grafana_pw, zabbix_pw)
