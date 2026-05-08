from typing import Optional


LOCATOR_STRATEGIES = ["id", "data-testid", "name", "aria-label", "css", "text", "xpath"]


class SelectorBuilder:
    def recommend_selector(self, element_info: dict) -> list[dict]:
        candidates = []

        if element_info.get("id"):
            candidates.append({
                "strategy": "id",
                "value": element_info["id"],
                "confidence": "high",
                "reason": "元素有唯一 id"
            })

        if element_info.get("data_testid"):
            candidates.append({
                "strategy": "data-testid",
                "value": element_info["data_testid"],
                "confidence": "high",
                "reason": "元素有 data-testid"
            })

        if element_info.get("name"):
            candidates.append({
                "strategy": "name",
                "value": element_info["name"],
                "confidence": "high",
                "reason": "元素有 name 属性"
            })

        if element_info.get("aria_label"):
            candidates.append({
                "strategy": "aria-label",
                "value": element_info["aria_label"],
                "confidence": "medium",
                "reason": "元素有 aria-label"
            })

        if element_info.get("text") and element_info.get("tag") in ("button", "a", "span"):
            candidates.append({
                "strategy": "text",
                "value": element_info["text"],
                "confidence": "medium",
                "reason": "元素有可见文本"
            })

        css_value = element_info.get("css")
        if not css_value and element_info.get("class"):
            classes = element_info["class"].split()
            css_value = "." + ".".join(classes)
        if css_value:
            candidates.append({
                "strategy": "css",
                "value": css_value,
                "confidence": "medium",
                "reason": "CSS 选择器"
            })

        if element_info.get("xpath"):
            candidates.append({
                "strategy": "xpath",
                "value": element_info["xpath"],
                "confidence": "low",
                "reason": "XPath 兜底"
            })

        return candidates

    def build_playwright_locator(self, selector: dict) -> str:
        strategy = selector.get("strategy", "css")
        value = selector.get("value", "")

        if strategy == "css":
            return value
        elif strategy == "xpath":
            return f"xpath={value}"
        elif strategy == "text":
            return f"text={value}"
        elif strategy == "role":
            return f"role={value}"
        elif strategy == "id":
            return f"#{value}"
        elif strategy == "name":
            return f"[name='{value}']"
        elif strategy == "data-testid":
            return f"[data-testid='{value}']"
        elif strategy == "aria-label":
            return f"[aria-label='{value}']"
        return value