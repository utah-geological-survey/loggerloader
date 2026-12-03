import logging
from pathlib import Path
from typing import Optional, Union


def configure_logging(
    log_file: Optional[Union[str, Path]] = None,
    level: Union[int, str] = logging.INFO,
    root_level: Union[int, str] = logging.INFO,
    clear_file: bool = True,
    console: bool = True,
) -> logging.Logger:
    """
    Configure console and optional file logging for ``loggerloader`` in scripts and notebooks.

    Parameters
    ----------
    log_file : str or Path, optional
        Path to a log file. If None, logs are written to the console only.
    level : int or str, default logging.INFO
        Logging threshold for ``loggerloader`` modules (e.g., ``logging.INFO``, ``"DEBUG"``).
    root_level : int or str, default logging.WARNING
        Logging threshold for the root logger to suppress verbose third-party libraries
        (such as ``matplotlib`` or ``urllib3``) while keeping ``loggerloader`` verbose.
    clear_file : bool, default True
        If True, overwrite (truncate) ``log_file`` on initialization; if False, append.
    console : bool, default True
        If True, attach a console ``StreamHandler`` alongside any file handler.

    Returns
    -------
    logging.Logger
        The configured ``loggerloader`` package logger.
    """
    handlers: list[logging.Handler] = []

    if console:
        handlers.append(logging.StreamHandler())

    if log_file is not None:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        mode = "w" if clear_file else "a"
        handlers.append(logging.FileHandler(log_path, mode=mode, encoding="utf-8"))

    if not handlers:
        handlers.append(logging.NullHandler())

    logging.basicConfig(
        level=root_level,
        format="%(levelname)s [%(asctime)s] %(name)s.%(funcName)s() - %(message)s",
        datefmt="%H:%M:%S",
        handlers=handlers,
        force=True,
    )

    pkg_logger = logging.getLogger("loggerloader")
    pkg_logger.setLevel(level)
    return pkg_logger