from __future__ import annotations
import os, sys, time, threading, socket
from pathlib import Path
import uvicorn
import webview


def app_root() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parents[1]


def writable_data_dir() -> Path:
    base = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "ATLAS"
    base.mkdir(parents=True, exist_ok=True)
    return base


def free_local_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def main() -> None:
    root = app_root()
    os.environ["TERMINAL_DB_PATH"] = str(writable_data_dir() / "terminal.db")
    if getattr(sys, "frozen", False):
        sys.path.insert(0, str(Path(getattr(sys, "_MEIPASS", root))))
    else:
        sys.path.insert(0, str(root / "services" / "api"))

    from app.main import app
    port = free_local_port()
    config = uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning", access_log=False)
    server = uvicorn.Server(config)
    thread = threading.Thread(target=server.run, daemon=True, name="atlas-api")
    thread.start()

    url = f"http://127.0.0.1:{port}/"
    deadline = time.time() + 30
    while time.time() < deadline:
        if not thread.is_alive():
            raise RuntimeError("ATLAS API encerrou antes de iniciar.")
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=0.5):
                break
        except OSError:
            time.sleep(0.25)
    else:
        raise RuntimeError("Tempo esgotado ao iniciar o ATLAS.")

    try:
        webview.create_window("ATLAS — Independent Financial Workstation", url,
                              width=1440, height=900, min_size=(1024, 680),
                              background_color="#0b1220")
        webview.start(gui="edgechromium", debug=False)
    finally:
        server.should_exit = True
        thread.join(timeout=5)


if __name__ == "__main__":
    main()
