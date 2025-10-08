
# Python Fury Observability Guidelines

Fury observability for Python with Datadog, OpenTelemetry, and auto-instrumented Melitk toolkits.

---

## 1. Setup & Core Patterns

```python
# Complete observability setup
from melitk.metrics import DogStatsD; from melitk.otel import start_otel_tracing; from opentelemetry import trace
from contextlib import contextmanager; from functools import wraps; import time, os, asyncio; from collections import defaultdict

start_otel_tracing(); statsd = DogStatsD(); tracer = trace.get_tracer(__name__)

class ObservabilityConfig:
    DATADOG_AGENT_HOST = os.getenv('DATADOG_AGENT_HOST', 'localhost')
    OTEL_SERVICE_NAME = os.getenv('OTEL_SERVICE_NAME', 'python-service')
    OTEL_AGENT_ENDPOINT = os.getenv('OTEL_AGENT_ENDPOINT', 'otel-agent:4317')

def monitor_performance(metric_prefix: str, tags: list = None):
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            start_time = time.time()
            with tracer.start_as_current_span(f"{metric_prefix}") as span:
                span.set_attribute("service.name", ObservabilityConfig.OTEL_SERVICE_NAME)
                try:
                    result = await func(*args, **kwargs)
                    statsd.increment(f'{metric_prefix}.success', tags=tags)
                    statsd.timing(f'{metric_prefix}.duration', (time.time() - start_time) * 1000, tags=tags)
                    span.set_status(trace.Status(trace.StatusCode.OK)); return result
                except Exception as e:
                    statsd.increment(f'{metric_prefix}.error', tags=tags + [f'error:{type(e).__name__}'])
                    span.record_exception(e), span.set_status(trace.Status(trace.StatusCode.ERROR, str(e))); raise
        return wrapper
    return decorator

@contextmanager
def timed_operation(operation_name: str, tags: list = None):
    start_time = time.time()
    with tracer.start_as_current_span(operation_name) as span:
        try: yield span
        finally: statsd.timing(f'{operation_name}.duration', (time.time() - start_time) * 1000, tags=tags)

# Installation: poetry add melitk.metrics melitk.otel
```

## 2. Auto-Instrumented Clients & Framework Integration

```python
# Auto-instrumented Melitk clients (automatically create spans + metrics)
from melitk.restclient import RestClient; from melitk.kvsclient import KVSClient; from melitk.bigqueue import BigQueueClient
from melitk.object_storage import ObjectStorageClient; from melitk.auditclient import AuditClient

rest_client, kvs_client, bq_client = RestClient(), KVSClient(), BigQueueClient()
storage_client, audit_client = ObjectStorageClient(), AuditClient()

# Framework integration: FastAPI/Django/Flask
from fastapi import FastAPI; app = FastAPI(); start_otel_tracing()  # Auto-instruments framework
# Django: add 'melitk.otel' to INSTALLED_APPS | Flask: app = Flask(__name__); start_otel_tracing()

@monitor_performance('payment.process', tags=['service:payment'])
async def process_payment(payment_data: dict):
    statsd.increment('payment.attempts', tags=['method:credit_card'])
    response = await rest_client.post('/payment', payment_data)  # Auto-traced
    await audit_client.log({'action': 'payment_processed'})  # Auto-traced
    statsd.increment('payment.success', tags=['method:credit_card']); return response

async def process_order(order_id: str):
    with timed_operation('order.processing', tags=['region:us-east-1']) as span:
        span.set_attribute("order.id", order_id)
        preferences = await kvs_client.get(f'user:{order_id}:prefs')  # Auto-traced
        await bq_client.publish('order.created', {'id': order_id})  # Auto-traced
        statsd.increment('orders.processed', tags=['status:success'])

# New Relic (Legacy) - requires newrelic.ini
import newrelic.agent; @newrelic.agent.function_trace(); async def critical_operation(): pass
```

## 3. Health Checks, Error Handling & Circuit Breaker

```python
@app.get("/health")
async def health_check():
    checks, overall_healthy = {}, True
    for service, check_func in [("database", check_database_health), ("external_service", check_external_service_health)]:
        try:
            await check_func(); checks[service], statsd.increment(f'health.{service}.success') = "healthy", None
        except Exception: checks[service], statsd.increment(f'health.{service}.error'), overall_healthy = "unhealthy", None, False
    status = "healthy" if overall_healthy else "unhealthy"; statsd.gauge('health.overall', 1 if overall_healthy else 0)
    return {"status": status, "checks": checks, "timestamp": datetime.utcnow().isoformat()}

async def check_database_health(): pass
async def check_external_service_health(): pass

async def process_order_with_error_handling(order_data: dict):
    with tracer.start_as_current_span("process_order") as span:
        try:
            result = await order_service.create(order_data)
            statsd.increment('orders.success', tags=['region:us-east-1'])
            span.set_status(trace.Status(trace.StatusCode.OK)); return result
        except (ValidationError, PaymentError) as e:
            error_type = 'validation_error' if isinstance(e, ValidationError) else 'payment_error'
            statsd.increment(f'orders.{error_type}', tags=['region:us-east-1', f'code:{getattr(e, "code", "unknown")}'])
            span.record_exception(e), span.set_status(trace.Status(trace.StatusCode.ERROR, str(e))); raise
        except Exception as e:
            statsd.increment('orders.unexpected_error', tags=['region:us-east-1'])
            span.record_exception(e), span.set_status(trace.Status(trace.StatusCode.ERROR, str(e))); raise

class CircuitBreaker:
    def __init__(self, failure_threshold: int = 5, recovery_timeout: int = 60):
        self.failure_threshold, self.recovery_timeout = failure_threshold, recovery_timeout
        self.failure_count, self.last_failure_time, self.state = 0, None, "closed"
    
    async def call(self, func, *args, **kwargs):
        if self.state == "open":
            if (time.time() - self.last_failure_time) > self.recovery_timeout:
                self.state = "half-open"; statsd.increment('circuit_breaker.half_open', tags=['service:external'])
            else: statsd.increment('circuit_breaker.rejected', tags=['service:external']); raise Exception("Circuit breaker is open")
        try:
            result = await func(*args, **kwargs)
            self.failure_count, self.state = 0, "closed"; statsd.increment('circuit_breaker.success', tags=['service:external']); return result
        except Exception as e:
            self.failure_count += 1; self.last_failure_time = time.time()
            if self.failure_count >= self.failure_threshold: self.state = "open"; statsd.increment('circuit_breaker.opened', tags=['service:external'])
            statsd.increment('circuit_breaker.failure', tags=['service:external']); raise
```

## 4. Performance Optimization & Testing

```python
class AsyncMetricsCollector:
    def __init__(self): self.statsd, self.metrics_queue = DogStatsD(), asyncio.Queue()
    async def start(self): self.background_task = asyncio.create_task(self._process_metrics())
    async def record_metric(self, metric_type: str, name: str, value: float, tags: list): await self.metrics_queue.put((metric_type, name, value, tags))
    async def _process_metrics(self):
        while True:
            try: metric_type, name, value, tags = await self.metrics_queue.get(); getattr(self.statsd, metric_type)(name, value if metric_type != 'increment' else 1, tags=tags)
            except Exception as e: logger.error(f"Error processing metric: {e}")

class BatchMetricsProcessor:
    def __init__(self, batch_size: int = 100, flush_interval: int = 10): self.batch_size, self.flush_interval = batch_size, flush_interval; self.metrics_buffer, self.statsd = defaultdict(list), DogStatsD()
    async def start(self): self.flush_task = asyncio.create_task(self._periodic_flush())
    async def add_metric(self, name: str, value: float, tags: list): self.metrics_buffer[name].append((value, tags)); if len(self.metrics_buffer[name]) >= self.batch_size: await self._flush_metric(name)
    async def _flush_metric(self, name: str): values = self.metrics_buffer[name]; self.metrics_buffer[name] = []; for value, tags in values: self.statsd.increment(name, tags=tags)
    async def _periodic_flush(self):
        while True: await asyncio.sleep(self.flush_interval); for name in list(self.metrics_buffer.keys()): if self.metrics_buffer[name]: await self._flush_metric(name)

import pytest; from unittest.mock import patch
@pytest.fixture
def mock_statsd(): with patch('melitk.metrics.DogStatsD') as mock: yield mock.return_value

def test_order_processing_metrics(mock_statsd):
    order_service.create_order(order_data)
    mock_statsd.increment.assert_called_with('orders.created', tags=['region:us-east-1', 'status:success'])
    mock_statsd.timing.assert_called_with('orders.processing_time', pytest.approx(1.5, rel=0.1), tags=['region:us-east-1'])
```

## 5. Configuration & Best Practices

```python
class FuryObservabilityConfig:
    @classmethod
    def setup(cls):
        os.environ.setdefault('OTEL_SERVICE_NAME', 'my-python-service'); os.environ.setdefault('OTEL_TRACES_EXPORTER', 'otlp')
        os.environ.setdefault('OTEL_EXPORTER_OTLP_ENDPOINT', 'http://otel-agent:4317'); start_otel_tracing(); return DogStatsD()

config = FuryObservabilityConfig(); statsd = config.setup()
```

```dockerfile
FROM hub.furycloud.io/mercadolibre/python3.11-distroless:latest
ENV PYTHONPATH=/app OTEL_SERVICE_NAME=my-python-service OTEL_TRACES_EXPORTER=otlp OTEL_EXPORTER_OTLP_ENDPOINT=http://otel-agent:4317 DATADOG_AGENT_HOST=datadog-agent DATADOG_AGENT_PORT=8125
COPY --from=builder /app /app
WORKDIR /app
EXPOSE 8000
CMD ["python", "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### ✅ Required Patterns
- **Melitk clients**: Use auto-instrumented melitk.* clients (restclient, kvsclient, bigqueue, object_storage, auditclient)
- **melitk.otel**: Use `start_otel_tracing()` instead of manual OpenTelemetry setup
- **melitk.metrics**: Use `DogStatsD` from melitk.metrics, never raw StatsD clients
- **Low-cardinality tags**: Use service, region, status - avoid user IDs, request IDs, unique identifiers
- **Async patterns**: Use async metrics collection for high-throughput applications
- **Error handling**: Always handle metrics/tracing errors gracefully
- **Environment config**: Use Fury environment variables and configuration patterns

### ❌ Anti-Patterns
- **High-cardinality tags**: Never use user IDs, request IDs, or unique identifiers as tags
- **Metric explosion**: Avoid dynamic metric names that grow unbounded
- **Over-instrumentation**: Don't create spans for every function call
- **Sensitive data**: Never include PII, passwords, or secrets in span attributes
- **Manual clients**: Don't use raw StatsD, OpenTelemetry, or non-Melitk clients
- **Missing sampling**: Always configure appropriate sampling rates for production

### Basic Usage
```python
# Metrics: statsd.increment('orders.created', tags=['region:us-east-1', 'status:success'])
# statsd.gauge('active_users', 150, tags=['region:us-east-1']); statsd.histogram('order.processing_time', 1.5, tags=['payment_method:credit_card'])
# statsd.timing('api.response_time', 250, tags=['endpoint:orders', 'method:POST'])
# Tracing: with tracer.start_as_current_span("process_order") as span: span.set_attribute("order.id", order_id); span.set_attribute("service.name", "order-service")
```

**Architecture**: App → (DogStatsD + OTEL Agent) → (Datadog + Distributed Tracing) → Dashboards  
**Auto-instrumentation**: FastAPI, Django, Flask, HTTP clients, DB queries via Melitk toolkits

---

## Cross-References
- **python-logging.md** - Structured logging with correlation IDs
- **python-frameworks.md** - Framework-specific patterns
- **python-security-patterns-rules_v1.md** - Security considerations
- **.agentic-rules/common/observability.md** - General observability principles
