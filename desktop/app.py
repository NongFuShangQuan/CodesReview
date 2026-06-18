import logging
import threading
import time
from pathlib import Path

import httpx
import uvicorn
import webview

from backend.app import app
from backend.logging_config import setup_logging

logger = logging.getLogger('desktop')


def _start_server():
    uvicorn.run(app, host='127.0.0.1', port=18910, log_level='warning')


def _wait_for_backend(timeout: float = 15.0) -> None:
    start = time.monotonic()
    while time.monotonic() - start < timeout:
        try:
            resp = httpx.get('http://127.0.0.1:18910/api/health', timeout=1.0)
            if resp.status_code == 200:
                return
        except Exception:
            time.sleep(0.2)
    raise RuntimeError('后端启动超时')


def main():
    setup_logging()
    logger.info('桌面客户端启动中')
    server_thread = threading.Thread(target=_start_server, daemon=True)
    server_thread.start()
    _wait_for_backend()
    window = webview.create_window('代码审查大师', url='http://127.0.0.1:18910', width=1100, height=800)
    webview.start()


if __name__ == '__main__':
    main()
