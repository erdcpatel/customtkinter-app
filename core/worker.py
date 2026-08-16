import threading
import traceback
from typing import Callable, Any, Optional
import tkinter as tk


class TaskContext:
    """Provides cancellation tokens and reporting functions to running tasks."""

    def __init__(self, root: tk.Misc, cancel_event: threading.Event,
                 on_progress: Optional[Callable[[float, str], None]] = None,
                 on_log: Optional[Callable[[str], None]] = None):
        self._root = root
        self._cancel_event = cancel_event
        self._on_progress = on_progress
        self._on_log = on_log

    @property
    def is_cancelled(self) -> bool:
        return self._cancel_event.is_set()

    def check_cancelled(self) -> None:
        if self._cancel_event.is_set():
            raise InterruptedError("Task was cancelled by user.")

    def set_progress(self, value: float, text: str = "") -> None:
        """Safe thread-to-GUI dispatch for progress update (value: 0.0 to 1.0)."""
        if self._on_progress and self._root:
            self._root.after(0, self._on_progress, value, text)

    def log(self, message: str) -> None:
        """Safe thread-to-GUI dispatch for status log output."""
        if self._on_log and self._root:
            self._root.after(0, self._on_log, message)


class BackgroundWorker:
    """Manages thread-safe asynchronous task execution for CustomTkinter."""

    def __init__(self, root: tk.Misc):
        self.root = root
        self._active_thread: Optional[threading.Thread] = None
        self._cancel_event = threading.Event()

    @property
    def is_running(self) -> bool:
        return self._active_thread is not None and self._active_thread.is_alive()

    def run(self,
            target: Callable[..., Any],
            args: tuple = (),
            kwargs: Optional[dict] = None,
            on_progress: Optional[Callable[[float, str], None]] = None,
            on_log: Optional[Callable[[str], None]] = None,
            on_success: Optional[Callable[[Any], None]] = None,
            on_error: Optional[Callable[[Exception, str], None]] = None,
            on_complete: Optional[Callable[[], None]] = None) -> threading.Thread:
        """
        Execute target in background thread.
        If target accepts 'context' parameter, a TaskContext is passed.
        """
        if kwargs is None:
            kwargs = {}

        self._cancel_event.clear()
        ctx = TaskContext(self.root, self._cancel_event, on_progress=on_progress, on_log=on_log)

        def runner():
            result = None
            error = None
            tb_str = ""

            try:
                # Check if target accepts ctx
                import inspect
                sig = inspect.signature(target)
                if "context" in sig.parameters or "ctx" in sig.parameters:
                    if "context" in sig.parameters:
                        kwargs["context"] = ctx
                    else:
                        kwargs["ctx"] = ctx

                result = target(*args, **kwargs)
            except Exception as e:
                error = e
                tb_str = traceback.format_exc()

            # Schedule callbacks on Tkinter main thread
            def dispatch_results():
                if error:
                    if on_error:
                        on_error(error, tb_str)
                else:
                    if on_success:
                        on_success(result)
                if on_complete:
                    on_complete()

            if self.root:
                self.root.after(0, dispatch_results)

        thread = threading.Thread(target=runner, daemon=True)
        self._active_thread = thread
        thread.start()
        return thread

    def cancel(self) -> None:
        """Signal running task to cancel."""
        self._cancel_event.set()
