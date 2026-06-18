"""
Extended logging utilities with context and error tracking.
Расширенные утилиты логирования с контекстом и отслеживанием ошибок.
Розширені утиліти логування з контекстом та відстеженням помилок.
"""
import sys
import traceback
from typing import Optional, Dict, Any, Union
from functools import wraps
from datetime import datetime
import threading

from utils.logger import get_logger

logger = get_logger("logging_ext")


class LogContext:
    """Context manager for logging with additional context."""
    
    _context_local = threading.local()
    
    def __init__(self, **kwargs):
        self.kwargs = kwargs
        self._old_context = None
    
    def __enter__(self):
        self._old_context = getattr(LogContext._context_local, 'data', {})
        LogContext._context_local.data = {**self._old_context, **self.kwargs}
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        LogContext._context_local.data = self._old_context
    
    @classmethod
    def get_context(cls) -> Dict[str, Any]:
        """Get current context."""
        return getattr(cls._context_local, 'data', {})
    
    @classmethod
    def add(cls, **kwargs):
        """Add context values temporarily."""
        return cls(**kwargs)


def log_error_with_context(
    error: Exception,
    message: str = "",
    context: Optional[Dict[str, Any]] = None,
    include_traceback: bool = True
) -> None:
    """
    Log error with full context and traceback.
    
    Args:
        error: Exception to log
        message: Optional message prefix
        context: Additional context dictionary
        include_traceback: Whether to include traceback
    """
    ctx = LogContext.get_context()
    if context:
        ctx = {**ctx, **context}
    
    error_type = type(error).__name__
    error_msg = str(error)
    
    log_parts = [f"{message} [{error_type}] {error_msg}" if message else f"{error_type}: {error_msg}"]
    
    if ctx:
        context_str = " | ".join(f"{k}={v}" for k, v in ctx.items())
        log_parts.append(f"context: {context_str}")
    
    full_message = " | ".join(log_parts)
    
    if include_traceback:
        tb = traceback.format_exc()
        if tb and tb.strip() != "NoneType: None":
            logger.error(f"{full_message}\n{tb}")
        else:
            logger.error(full_message)
    else:
        logger.error(full_message)


def log_critical_error(
    error: Exception,
    message: str = "",
    context: Optional[Dict[str, Any]] = None
) -> str:
    """
    Log critical error and return crash report path.
    
    Args:
        error: Exception to log
        message: Optional message prefix
        context: Additional context
    
    Returns:
        Path to crash report
    """
    from utils.logger import log_crash_report
    
    ctx = LogContext.get_context()
    if context:
        ctx = {**ctx, **context}
    
    # Log with full context
    log_error_with_context(error, message, ctx, include_traceback=True)
    
    # Generate crash report
    report_path = log_crash_report(error, ctx)
    
    return report_path


def log_function_call(logger_instance=None):
    """
    Decorator to log function calls with arguments.
    
    Args:
        logger_instance: Logger instance to use (defaults to module logger)
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Get logger
            log = logger_instance or logger
            
            # Build argument string
            arg_str = ", ".join([
                *[repr(a) for a in args[1:]],  # Skip self
                *[f"{k}={repr(v)}" for k, v in kwargs.items()]
            ])
            
            # Truncate if too long
            if len(arg_str) > 200:
                arg_str = arg_str[:197] + "..."
            
            func_name = func.__name__
            class_name = args[0].__class__.__name__ if args else None
            
            if class_name:
                log.debug(f"CALL: {class_name}.{func_name}({arg_str})")
            else:
                log.debug(f"CALL: {func_name}({arg_str})")
            
            try:
                result = func(*args, **kwargs)
                log.debug(f"RETURN: {func_name} -> {repr(result)[:100]}")
                return result
            except Exception as e:
                log.error(f"ERROR in {func_name}: {type(e).__name__}: {e}")
                raise
        
        return wrapper
    return decorator


def log_function_call_silent(logger_instance=None):
    """
    Decorator that logs only errors, not successful calls.
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            log = logger_instance or logger
            func_name = func.__name__
            class_name = args[0].__class__.__name__ if args else None
            full_name = f"{class_name}.{func_name}" if class_name else func_name
            
            try:
                return func(*args, **kwargs)
            except Exception as e:
                log.error(f"ERROR in {full_name}: {type(e).__name__}: {e}")
                raise
        
        return wrapper
    return decorator


def log_operation(operation_name: str, log_level: str = "info"):
    """
    Context manager for logging operations with timing.
    
    Usage:
        with log_operation("loading config"):
            # do something
    
    Args:
        operation_name: Name of the operation
        log_level: Log level for success message
    """
    class _OperationContext:
        def __enter__(self):
            self.start_time = datetime.now()
            logger.debug(f"START: {operation_name}")
            return self
        
        def __exit__(self, exc_type, exc_val, exc_tb):
            elapsed = (datetime.now() - self.start_time).total_seconds()
            
            if exc_type:
                logger.error(f"FAILED: {operation_name} after {elapsed:.3f}s: {exc_type.__name__}: {exc_val}")
            else:
                if log_level == "info":
                    logger.info(f"DONE: {operation_name} in {elapsed:.3f}s")
                elif log_level == "debug":
                    logger.debug(f"DONE: {operation_name} in {elapsed:.3f}s")
                else:
                    logger.info(f"DONE: {operation_name} in {elapsed:.3f}s")
    
    return _OperationContext()


__all__ = [
    'LogContext',
    'log_error_with_context',
    'log_critical_error',
    'log_function_call',
    'log_function_call_silent',
    'log_operation',
]