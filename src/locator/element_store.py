import os
import json
import yaml
from typing import Optional


class ElementStore:
    def __init__(self, store_path: str = "./elements/"):
        self.store_path = store_path
        os.makedirs(store_path, exist_ok=True)

    def _get_site_file(self, site: str) -> str:
        return os.path.join(self.store_path, f"{site}.json")

    def _load_site_data(self, site: str) -> dict:
        file_path = self._get_site_file(site)
        if os.path.exists(file_path):
            with open(file_path, "r", encoding="utf-8") as f:
                return json.load(f)
        return {"site": site, "pages": {}}

    def _save_site_data(self, site: str, data: dict) -> None:
        file_path = self._get_site_file(site)
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def save_element(self, site: str, page: str,
                     element_name: str, element_data: dict) -> None:
        data = self._load_site_data(site)
        if page not in data["pages"]:
            data["pages"][page] = {"elements": {}}
        data["pages"][page]["elements"][element_name] = element_data
        self._save_site_data(site, data)

    def load_element(self, site: str, page: str,
                     element_name: str) -> Optional[dict]:
        data = self._load_site_data(site)
        try:
            return data["pages"][page]["elements"][element_name]
        except KeyError:
            return None

    def list_elements(self, site: str, page: str = None) -> list:
        data = self._load_site_data(site)
        if page:
            try:
                return list(data["pages"][page]["elements"].items())
            except KeyError:
                return []
        result = []
        for page_name, page_data in data.get("pages", {}).items():
            for elem_name, elem_data in page_data.get("elements", {}).items():
                result.append((page_name, elem_name, elem_data))
        return result

    def delete_element(self, site: str, page: str,
                       element_name: str) -> None:
        data = self._load_site_data(site)
        try:
            del data["pages"][page]["elements"][element_name]
            self._save_site_data(site, data)
        except KeyError:
            pass

    def export_to_yaml_step(self, site: str, page: str,
                            element_name: str, action: str,
                            value: str = "") -> str:
        elem = self.load_element(site, page, element_name)
        if not elem:
            return ""
        step = {
            "id": element_name,
            "action": action,
            "params": {
                "locator": {
                    "strategy": elem.get("strategy"),
                    "value": elem.get("value"),
                }
            }
        }
        if value:
            step["params"]["value"] = value
        if elem.get("frame"):
            step["params"]["locator"]["frame"] = elem["frame"]
        return yaml.dump([step], allow_unicode=True, default_flow_style=False)