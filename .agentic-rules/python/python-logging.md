
# Python Fury Logging Guidelines

Python structured logging for Fury Logs Service with correlation IDs, data sanitization, and framework integration.

---

## 1. Core Setup & Sanitization

```python
import structlog, logging, sys, os, uuid, re, json, asyncio
from contextvars import ContextVar
from datetime import datetime
from typing import Dict, Any
from opentelemetry import trace

# Context variables
request_id_var: ContextVar = ContextVar('request_id', default=None)
trace_id_var: ContextVar = ContextVar('trace_id', default=None)
service_name_var: ContextVar = ContextVar('service_name', default='unknown')

class FuryLogSanitizer:
    SENSITIVE_PATTERNS = {
        'email': re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'),
        'phone': re.compile(r'(\+?1?[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}'),
        'credit_card': re.compile(r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b'),
        'token': re.compile(r'(?i)(bearer|token|jwt|api_key|secret|password)\s*[=:]\s*["\']?([^\s"\']+)["\']?'),
    }
    SENSITIVE_KEYS = {'password', 'token', 'secret', 'key', 'authorization', 'auth', 'credit_card', 'card_number', 'cvv', 'email', 'phone', 'mobile'}
    
    def sanitize_dict(self, data: Dict[str, Any]) -> Dict[str, Any]:
        if not isinstance(data, dict): return data
        sanitized = {}
        for key, value in data.items():
            if any(s in key.lower() for s in self.SENSITIVE_KEYS):
                sanitized[key] = "[REDACTED]"
            elif isinstance(value, str):
                sanitized[key] = self.sanitize_string(value)
            elif isinstance(value, dict):
                sanitized[key] = self.sanitize_dict(value)
            else:
                sanitized[key] = value
        return sanitized
    
    def sanitize_string(self, text: str) -> str:
        if not isinstance(text, str): return text
        sanitized = text
        for pattern_name, pattern in self.SENSITIVE_PATTERNS.items():
            sanitized = pattern.sub(r'\1: [REDACTED]' if pattern_name == 'token' else '[REDACTED]', sanitized)
        return sanitized

def fury_sanitize_processor(logger, method_name, event_dict):
    return FuryLogSanitizer().sanitize_dict(event_dict)

# ❌ Never write to files - ✅ Stdout only for Fury
logging.basicConfig(stream=sys.stdout, level=logging.INFO, format='%(message)s')
structlog.configure(
    processors=[structlog.contextvars.merge_contextvars, structlog.processors.TimeStamper(fmt="ISO"), 
                structlog.processors.add_log_level, fury_sanitize_processor, structlog.processors.JSONRenderer()],
    wrapper_class=structlog.make_filtering_bound_logger(logging.INFO),
    logger_factory=structlog.PrintLoggerFactory(file=sys.stdout), cache_logger_on_first_use=True,
)
```

## 2. Middleware & Tracing

```python
class FuryLoggingMiddleware:
    def __init__(self, app, service_name: str):
        self.app, self.service_name = app, service_name
    
    async def __call__(self, scope, receive, send):
        if scope["type"] == "http":
            headers = dict(scope["headers"])
            request_id = headers.get(b"x-request-id", b"").decode() or str(uuid.uuid4())
            trace_id = headers.get(b"x-trace-id", b"").decode()
            span_id = headers.get(b"x-span-id", b"").decode()
            
            request_id_var.set(request_id), trace_id_var.set(trace_id), service_name_var.set(self.service_name)
            structlog.contextvars.bind_contextvars(correlation_id=request_id, trace_id=trace_id, span_id=span_id, service=self.service_name)
        await self.app(scope, receive, send)

async def process_with_tracing(data: dict):
    logger, tracer = structlog.get_logger(), trace.get_tracer(__name__)
    with tracer.start_as_current_span("process_data") as span:
        span.set_attribute("data.id", data.get("id"))
        trace_id_var.set(format(span.get_span_context().trace_id, '032x'))
        try:
            logger.info("Processing data", data_id=data.get("id"))
            result = await process_data(data)
            logger.info("Data processed successfully", result_id=result.id)
            return result
        except Exception as e:
            logger.error("Processing failed", error=str(e), error_type=type(e).__name__)
            span.record_exception(e), raise
```

## 3. Logger Classes & Patterns

```python
class FuryLogger:
    def __init__(self, service_name: str):
        self.service_name, self.logger = service_name, structlog.get_logger()
    
    def log_structured(self, level: str, message: str, **kwargs):
        log_entry = {"timestamp": datetime.utcnow().isoformat() + "Z", "level": level.upper(), "message": message,
                    "service": self.service_name, "correlation_id": request_id_var.get(), "trace_id": trace_id_var.get(), **kwargs}
        log_entry = {k: v for k, v in log_entry.items() if v is not None}
        getattr(self.logger, level.lower())(message, **log_entry)
    
    def info(self, message: str, **kwargs): self.log_structured("INFO", message, **kwargs)
    def error(self, message: str, error: Exception = None, **kwargs):
        if error: kwargs.update({"error": str(error), "error_type": type(error).__name__})
        self.log_structured("ERROR", message, **kwargs)
    def log_user_action(self, action: str, user_id: str, **details):
        self.info(f"User action: {action}", event_type="USER_ACTION", user_id=user_id, action=action, **details)
    def log_security_event(self, event: str, severity: str, **details):
        level = "warning" if severity == "medium" else "error"
        getattr(self.logger, level)(f"Security event: {event}", event_type="SECURITY_EVENT", event=event, severity=severity, **details)

class FuryBatchLogger:
    def __init__(self, service_name: str, batch_size: int = 100):
        self.service_name, self.batch_size, self.log_batch = service_name, batch_size, []
        self.sanitizer = FuryLogSanitizer()
    
    async def log_batch(self, level: str, message: str, **kwargs):
        log_entry = {"timestamp": datetime.utcnow().isoformat() + "Z", "level": level.upper(),
                    "message": message, "service": self.service_name, **kwargs}
        self.log_batch.append(self.sanitizer.sanitize_dict(log_entry))
        if len(self.log_batch) >= self.batch_size: await self._flush_batch()
    
    async def _flush_batch(self):
        for entry in self.log_batch: print(json.dumps(entry, ensure_ascii=False), flush=True)
        self.log_batch.clear()

class FuryLoggingConfig:
    def __init__(self):
        self.service_name = os.getenv("SERVICE_NAME", "unknown")
        self.log_level = os.getenv("LOG_LEVEL", "INFO")
        self.environment = os.getenv("ENVIRONMENT", "development")
    
    def configure_fury_logging(self):
        structlog.configure(
            processors=[structlog.contextvars.merge_contextvars, structlog.processors.TimeStamper(fmt="ISO"),
                       structlog.processors.add_log_level, fury_sanitize_processor, structlog.processors.JSONRenderer()],
            wrapper_class=structlog.make_filtering_bound_logger(self.log_level),
            logger_factory=structlog.PrintLoggerFactory(file=sys.stdout), cache_logger_on_first_use=True)
        structlog.contextvars.bind_contextvars(service=self.service_name, environment=self.environment)
        return structlog.get_logger()
```

## 4. Framework Integration

```python
# FastAPI
from fastapi import FastAPI
app = FastAPI()
app.add_middleware(FuryLoggingMiddleware, service_name="my-service")

# Django
class DjangoFuryLoggingMiddleware:
    def __init__(self, get_response): self.get_response = get_response
    def __call__(self, request):
        request_id = request.META.get('HTTP_X_REQUEST_ID') or str(uuid.uuid4())
        request_id_var.set(request_id), structlog.contextvars.bind_contextvars(correlation_id=request_id)
        return self.get_response(request)

LOGGING = {'version': 1, 'disable_existing_loggers': False,
          'handlers': {'console': {'class': 'logging.StreamHandler', 'stream': sys.stdout}},
          'root': {'handlers': ['console'], 'level': 'INFO'}}

# Flask
from flask import Flask, request
app = Flask(__name__)

@app.before_request
def set_fury_context():
    request_id = request.headers.get('X-Request-ID') or str(uuid.uuid4())
    trace_id = request.headers.get('X-Trace-ID')
    request_id_var.set(request_id), trace_id_var.set(trace_id)
    structlog.contextvars.bind_contextvars(correlation_id=request_id, trace_id=trace_id)

# Loguru Alternative
from loguru import logger
logger.remove()
logger.add(sys.stdout, serialize=True, level=os.getenv("LOG_LEVEL", "INFO"), enqueue=True)
logger.info("Service started", service="payment-service", version="1.2.3")
```

## 5. Usage & Best Practices

```python
# Basic Setup & Usage
config = FuryLoggingConfig()
logger = config.configure_fury_logging()

# Standard Patterns
fury_logger = FuryLogger("my-service")
fury_logger.info("User login", user_id="123", ip_address="192.168.1.1")
fury_logger.error("Payment failed", error=Exception("Card declined"), amount=100.00)
fury_logger.log_user_action("login", "user123", ip="192.168.1.1", success=True)
fury_logger.log_security_event("failed_login", "high", user_id="456", attempts=5)

# High-Volume Scenarios
batch_logger = FuryBatchLogger("my-service")
await batch_logger.log_batch("INFO", "Batch processed", items=1000)
```

### ✅ Required Patterns
- **JSON stdout only**: Never files, always structured JSON to stdout/stderr
- **Correlation IDs**: Always propagate X-Request-ID, X-Trace-ID, X-Span-ID headers  
- **Data sanitization**: Redact passwords, tokens, PII, credit cards, sensitive data
- **Service context**: Include service name, environment, version in logs
- **Error details**: Log error type, message, stack traces for debugging
- **Async logging**: Use enqueue=True (loguru) or async patterns for high-throughput

### ❌ Anti-Patterns  
- **File logging**: Never write logs to files in Fury
- **Sensitive data**: Never log passwords, tokens, credit cards, emails, PII
- **Missing correlation**: Always include request/trace IDs from headers
- **Unstructured logs**: Always use structured JSON, never plain strings
- **Blocking I/O**: Use async logging for high-throughput applications
- **No sanitization**: Always sanitize user input and sensitive data

**Architecture**: Application → stdout/stderr → Fury Logs Service → ElasticSearch → Grafana  
**Storage**: 2 days default, 7 days rehydration | **Access**: Grafana, Fury frontend (Ops > Logs), CLI  
**Quotas**: Daily volume limits per tier

---

## Cross-References
- **.agentic-rules/common/logging.md** - Fury logging standards
- **python-observability.md** - OpenTelemetry integration  
- **python-security-patterns-rules_v1.md** - Security considerations
- **python-frameworks.md** - Framework-specific patterns
