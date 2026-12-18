"""Run the demo with `python -m rag_demo`."""

from __future__ import annotations

import uvicorn


def main() -> None:
    uvicorn.run("rag_demo.app:app", host="127.0.0.1", port=8000, reload=False)


if __name__ == "__main__":
    main()
