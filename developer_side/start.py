import datetime
import threading
from collections import deque
from typing import Optional

import config_store
import extract_html

# ==========================================
# BACKGROUND RUNNER STATE (FOR FASTAPI UI)
# ==========================================

_lock = threading.Lock()
_stop_event = threading.Event()
_worker: Optional[threading.Thread] = None
_logs: deque[str] = deque(maxlen=400)
_state = {
    "running": False,
    "started_at": None,
    "finished_at": None,
    "current_category": None,
    "current_keyword": None,
    "completed_tasks": 0,
    "total_tasks": 0,
    "last_error": None,
}


def _append_log(msg: str) -> None:
    ts = datetime.datetime.now().strftime("%H:%M:%S")
    line = f"[{ts}] {msg}"
    print(line)
    with _lock:
        _logs.append(line)


def get_runner_state() -> dict:
    with _lock:
        return {
            **_state,
            "logs": list(_logs),
        }


def stop_scrape() -> bool:
    with _lock:
        if not _state["running"]:
            return False
        _stop_event.set()
    _append_log("Stop signal sent. Finishing current step...")
    return True


def _run_tasks(
    tasks: list[tuple[str, str]],
    location: str,
    scroll_limit: int,
    auto_sync_db: bool,
    headless: bool,
):
    driver = None
    try:
        _append_log(
            f"Starting LinkedIn scraper ({len(tasks)} search task(s)) | "
            f"Location='{location}' | Scroll Limit={scroll_limit} | "
            f"Auto-Sync DB={auto_sync_db} | Hidden={headless}"
        )
        driver = extract_html.create_driver(headless=headless)

        for idx, (category, job) in enumerate(tasks, start=1):
            if _stop_event.is_set():
                _append_log("Scrape cancelled by user.")
                break

            with _lock:
                _state["current_category"] = category
                _state["current_keyword"] = job

            _append_log(f"=== [{idx}/{len(tasks)}] {category} -> '{job}' ===")
            try:
                extract_html.start_scraping(
                    job,
                    location,
                    scroll_limit,
                    category,
                    auto_sync_db=auto_sync_db,
                    headless=headless,
                    stop_event=_stop_event,
                    log_fn=_append_log,
                    driver=driver,
                )
            except Exception as exc:
                with _lock:
                    _state["last_error"] = f"{category} / {job}: {exc}"
                _append_log(f"ERROR while scraping '{job}': {exc}")
                # Recover cleanly if the Chrome session died mid-run
                try:
                    driver.current_url
                except Exception:
                    try:
                        driver.quit()
                    except Exception:
                        pass
                    if not _stop_event.is_set():
                        _append_log("Restarting Chrome session for remaining tasks...")
                        driver = extract_html.create_driver(headless=headless)
            finally:
                with _lock:
                    _state["completed_tasks"] = idx

        _append_log("ALL SELECTED JOB TASKS COMPLETED!")
    except Exception as exc:
        with _lock:
            _state["last_error"] = str(exc)
        _append_log(f"FATAL SCRAPER ERROR: {exc}")
    finally:
        if driver is not None:
            try:
                driver.quit()
            except Exception:
                pass
        with _lock:
            _state["running"] = False
            _state["current_category"] = None
            _state["current_keyword"] = None
            _state["finished_at"] = datetime.datetime.now().isoformat(timespec="seconds")


def start_background_scrape(
    selected_categories: Optional[list[str]] = None,
    single_category: Optional[str] = None,
    single_keyword: Optional[str] = None,
) -> dict:
    global _worker
    with _lock:
        if _state["running"]:
            raise RuntimeError("A scrape job is already running.")

    cfg = config_store.load_config()
    tasks: list[tuple[str, str]] = []

    if single_category and single_keyword:
        tasks.append((single_category, single_keyword))
    else:
        for cat, titles in cfg["JOB_CATEGORIES"].items():
            if selected_categories is not None and cat not in selected_categories:
                continue
            for job in titles:
                tasks.append((cat, job))

    if not tasks:
        raise ValueError("No job keywords selected to scrape.")

    _stop_event.clear()
    with _lock:
        _logs.clear()
        _state.update({
            "running": True,
            "started_at": datetime.datetime.now().isoformat(timespec="seconds"),
            "finished_at": None,
            "current_category": None,
            "current_keyword": None,
            "completed_tasks": 0,
            "total_tasks": len(tasks),
            "last_error": None,
        })

    _worker = threading.Thread(
        target=_run_tasks,
        args=(
            tasks,
            cfg["LOCATION"],
            cfg["SCROLL_LIMIT"],
            cfg["AUTO_SYNC_DB"],
            cfg["HEADLESS"],
        ),
        daemon=True,
    )
    _worker.start()
    return get_runner_state()


# ==========================================
# CLI ENTRY POINT (python start.py)
# ==========================================

if __name__ == "__main__":
    cfg = config_store.load_config()
    print("Starting LinkedIn Job Scraper...")
    shared_driver = extract_html.create_driver(headless=cfg["HEADLESS"])

    try:
        for category, job_titles in cfg["JOB_CATEGORIES"].items():
            print("\n====================================")
            print("CATEGORY:", category)
            print("====================================")

            for job in job_titles:
                print("\nSearching Job:", job)
                try:
                    extract_html.start_scraping(
                        job,
                        cfg["LOCATION"],
                        cfg["SCROLL_LIMIT"],
                        category,
                        auto_sync_db=cfg["AUTO_SYNC_DB"],
                        headless=cfg["HEADLESS"],
                        driver=shared_driver,
                    )
                except Exception as e:
                    print("Error while scraping:", job)
                    print("Error:", e)
                    continue
    finally:
        try:
            shared_driver.quit()
        except Exception:
            pass

    print("\n====================================")
    print("ALL JOB CATEGORIES COMPLETED!")
    print("====================================")
