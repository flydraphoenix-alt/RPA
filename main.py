#!/usr/bin/env python
"""
RPA Flow Automation - Main Entry Point

Usage:
    python main.py              # Launch GUI
    python main.py gui          # Launch GUI
    python main.py run <flow.yaml>  # Run flow in CLI mode
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def run_cli(flow_path):
    import asyncio
    from src.core.flow_engine import FlowEngine

    async def _run():
        engine = FlowEngine(config={"headless": False})
        result = await engine.run_flow(flow_path)
        if result.success:
            print(f"Flow completed successfully")
        else:
            print(f"Flow failed: {result.error}")
        return result

    return asyncio.run(_run())


def main():
    if len(sys.argv) >= 3 and sys.argv[1] == "run":
        flow_path = sys.argv[2]
        print(f"Running flow: {flow_path}")
        result = run_cli(flow_path)
        sys.exit(0 if result.success else 1)
    else:
        from src.gui.main_window import run_gui
        run_gui()


if __name__ == "__main__":
    main()
