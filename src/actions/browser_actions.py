import sys
import os
from typing import Any, Optional
from playwright.async_api import async_playwright, Page, Browser, BrowserContext


LOCATOR_STRATEGIES = {
    "css": lambda v: v,
    "xpath": lambda v: f"xpath={v}",
    "text": lambda v: f"text={v}",
    "role": lambda v: f"role={v}",
    "id": lambda v: f"#{v}",
    "name": lambda v: f"[name='{v}']",
    "data-testid": lambda v: f"[data-testid='{v}']",
    "aria-label": lambda v: f"[aria-label='{v}']",
}


class BrowserActions:
    def __init__(self, config: dict = None):
        self.config = config or {}
        self.config.setdefault("timeout", 30000)
        self.config.setdefault("headless", False)
        self.config.setdefault("chromium_path", None)
        self._playwright = None
        self._browser: Optional[Browser] = None
        self._context: Optional[BrowserContext] = None
        self._page: Optional[Page] = None

    def build_locator_string(self, locator: dict) -> str:
        strategy = locator.get("strategy", "css")
        value = locator.get("value", "")
        builder = LOCATOR_STRATEGIES.get(strategy, LOCATOR_STRATEGIES["css"])
        return builder(value)

    async def start(self) -> None:
        from src.actions.browser_config import resolve_chromium_path

        self._playwright = await async_playwright().start()

        launch_args: dict = {"headless": self.config["headless"]}
        chromium_exe = resolve_chromium_path(self.config.get("chromium_path"))
        if chromium_exe:
            launch_args["executable_path"] = chromium_exe

        self._browser = await self._playwright.chromium.launch(**launch_args)
        self._context = await self._browser.new_context()
        self._page = await self._context.new_page()

    async def navigate(self, url: str, wait_until: str = "domcontentloaded") -> None:
        if self._page is None:
            raise RuntimeError("Browser not started. Call start() first.")
        await self._page.goto(url, wait_until=wait_until, timeout=self.config["timeout"])

    async def click(self, locator: dict, wait_after: int = 0,
                    force_z_index: bool = False, **kwargs) -> None:
        if self._page is None:
            raise RuntimeError("Browser not started. Call start() first.")
        locator_str = self.build_locator_string(locator)
        el = self._page.locator(locator_str)
        if locator.get("frame"):
            el = self._page.frame_locator(locator["frame"]).locator(locator_str)
        await el.click(timeout=self.config["timeout"])

    async def fill(self, locator: dict, value: str,
                   clear_first: bool = True, **kwargs) -> None:
        if self._page is None:
            raise RuntimeError("Browser not started. Call start() first.")
        locator_str = self.build_locator_string(locator)
        el = self._page.locator(locator_str)
        if locator.get("frame"):
            el = self._page.frame_locator(locator["frame"]).locator(locator_str)
        if clear_first:
            await el.fill("", timeout=self.config["timeout"])
        await el.fill(value, timeout=self.config["timeout"])

    async def extract(self, locator: dict, extract_type: str = "text",
                      columns: list = None, **kwargs) -> dict:
        if self._page is None:
            raise RuntimeError("Browser not started. Call start() first.")
        locator_str = self.build_locator_string(locator)
        el = self._page.locator(locator_str)
        if extract_type == "text":
            text = await el.text_content(timeout=self.config["timeout"])
            return {"text": text}
        elif extract_type == "attribute":
            attr_name = kwargs.get("attribute", "value")
            val = await el.get_attribute(attr_name, timeout=self.config["timeout"])
            return {"value": val}
        elif extract_type == "all_text":
            texts = await el.all_text_contents()
            return {"texts": texts}
        return {}

    async def check_state(self, locator: dict, **kwargs) -> dict:
        if self._page is None:
            raise RuntimeError("Browser not started. Call start() first.")
        locator_str = self.build_locator_string(locator)
        el = self._page.locator(locator_str)
        count = await el.count()
        visible = await el.is_visible() if count > 0 else False
        enabled = await el.is_enabled() if count > 0 else False
        return {"exists": count > 0, "visible": visible, "enabled": enabled}

    async def dialog_handle(self, dialog_type: str = "alert",
                            action: str = "accept",
                            input_value: str = "") -> None:
        if self._page is None:
            raise RuntimeError("Browser not started. Call start() first.")

        async def handler(dialog):
            if action == "accept":
                await dialog.accept(input_value if dialog_type == "prompt" else "")
            else:
                await dialog.dismiss()
        self._page.on("dialog", handler)

    async def take_screenshot(self, path: str = None) -> str:
        if self._page is None:
            raise RuntimeError("Browser not started. Call start() first.")
        return await self._page.screenshot(path=path)

    async def close(self) -> None:
        # Close in reverse order of creation: page -> context -> browser -> playwright
        try:
            if self._page:
                await self._page.close()
        except Exception:
            pass
        finally:
            self._page = None

        try:
            if self._context:
                await self._context.close()
        except Exception:
            pass
        finally:
            self._context = None

        try:
            if self._browser:
                await self._browser.close()
        except Exception:
            pass
        finally:
            self._browser = None

        try:
            if self._playwright:
                await self._playwright.stop()
        except Exception:
            pass
        finally:
            self._playwright = None

    async def wait(self, locator: dict = None, timeout: int = 30000,
                   state: str = "visible") -> None:
        if locator:
            if self._page is None:
                raise RuntimeError("Browser not started. Call start() first.")
            locator_str = self.build_locator_string(locator)
            el = self._page.locator(locator_str)
            await el.wait_for(state=state, timeout=timeout)
        else:
            import asyncio
            await asyncio.sleep(timeout / 1000.0)

    async def press_key(self, key: str, **kwargs) -> dict:
        if self._page is None:
            raise RuntimeError("Browser not started. Call start() first.")
        await self._page.keyboard.press(key)
        return {"key": key}
