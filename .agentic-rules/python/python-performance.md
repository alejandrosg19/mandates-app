# Python Performance Guidelines

Python-specific performance optimization techniques, profiling tools, and best practices for high-performance services on Fury PaaS.

---

## 1. Profiling & Fury Observability

```python
import cProfile, pstats, io, tracemalloc, os, time, timeit, statistics, threading, psutil
import newrelic.agent; from melitk.metrics import metrics_client; from opentelemetry import trace

# Basic profiling
def profile_function(func, *args, **kwargs):
    pr = cProfile.Profile(); pr.enable(); result = func(*args, **kwargs); pr.disable()
    s = io.StringIO(); pstats.Stats(pr, stream=s).sort_stats('cumulative').print_stats(); print(s.getvalue()); return result

# Production profiling with Fury scope
class FuryProfiler:
    def __init__(self): self.enabled = os.getenv('ENABLE_PROFILING') == 'true'; self.profiler = None
    def start(self): 
        if self.enabled: self.profiler = cProfile.Profile(); self.profiler.enable()
    def stop(self):
        if self.profiler: self.profiler.disable(); self.profiler.dump_stats(f'profile-{os.getenv("FURY_SCOPE_NAME", "unknown")}.prof')

# Memory profiling
def memory_profile():
    tracemalloc.start(); expensive_operation(); current, peak = tracemalloc.get_traced_memory()
    print(f"Scope {os.getenv('FURY_SCOPE_NAME', 'unknown')} - Current: {current/1024/1024:.1f} MB"); tracemalloc.stop()

# New Relic APM integration
newrelic.agent.initialize("newrelic.ini")
@newrelic.agent.function_trace()
def critical_function(): pass
def track_metric(name, value): newrelic.agent.record_custom_metric(f'Custom/Business/{name}', value)

# Datadog metrics with Fury scope
class FuryMetrics:
    def __init__(self): self.scope = os.getenv('FURY_SCOPE_NAME', 'unknown')
    def track_time(self, operation): return metrics_client.timer('fury.operation.duration', tags=[f'scope:{self.scope}', f'operation:{operation}'])

# OpenTelemetry tracing
def setup_tracing(): trace.set_tracer_provider(trace.TracerProvider()); return trace.get_tracer(__name__)
tracer = setup_tracing()
def traced_operation():
    with tracer.start_as_current_span("operation") as span: span.set_attribute("scope", os.getenv('FURY_SCOPE_NAME')); return perform_operation()
```

## 2. Data Structure & Memory Optimization

```python
from collections import deque, defaultdict; import numpy as np

# Efficient collections
class RequestQueue:
    def __init__(self): self._items = deque()
    def push(self, request): self._items.append(request)
    def pop(self): return self._items.popleft()

def group_by_scope(requests): groups = defaultdict(list); [groups[req.get('scope', 'unknown')].append(req) for req in requests]; return dict(groups)

# Memory optimization patterns
def process_logs_bad(log_file): return open(log_file).readlines()  # ❌ High memory
def process_logs_good(log_file):  # ✅ Low memory generator
    with open(log_file) as f: 
        for line in f: yield line.strip()

# __slots__ for memory efficiency
class APIRequest:
    __slots__ = ['method', 'path', 'headers', 'body']
    def __init__(self, method, path, headers, body): self.method, self.path, self.headers, self.body = method, path, headers, body

# NumPy optimization for metrics calculation
def calculate_metrics(requests):
    starts, ends = np.array([r['start'] for r in requests]), np.array([r['end'] for r in requests]); times = ends - starts
    return {'p50': np.percentile(times, 50), 'p95': np.percentile(times, 95), 'p99': np.percentile(times, 99), 'mean': np.mean(times)}
```

## 3. Function Optimization & Caching

```python
import functools

# LRU Cache for expensive operations
@functools.lru_cache(maxsize=128)
def get_config(key): return fetch_from_config_service(key)

# TTL Cache implementation
class TTLCache:
    def __init__(self, maxsize=128, ttl=300): self.maxsize, self.ttl, self.cache, self.timestamps = maxsize, ttl, {}, {}
    def get(self, key): return self.cache[key] if key in self.cache and time.time() - self.timestamps[key] < self.ttl else None
    def set(self, key, value):
        if len(self.cache) >= self.maxsize: oldest = min(self.timestamps.keys(), key=lambda k: self.timestamps[k]); del self.cache[oldest], self.timestamps[oldest]
        self.cache[key], self.timestamps[key] = value, time.time()

# Efficient iteration patterns
def process_requests_fast(requests): return [req['response_time'] for req in requests if req.get('status') == 200]  # List comprehension
def process_logs(entries): return (entry.parse() for entry in entries if entry.is_valid())  # Generator for large datasets
```

## 4. I/O & Network Optimization

```python
import json, pickle, requests; from requests.adapters import HTTPAdapter; from urllib3.util.retry import Retry; from pathlib import Path

# Efficient file operations
def write_batched(metrics, filepath, batch_size=1000):
    with filepath.open('w') as f: batch = []
    for metric in metrics: batch.append(json.dumps(metric)); [f.write('\n'.join(batch) + '\n'), batch.clear()] if len(batch) >= batch_size else None
    if batch: f.write('\n'.join(batch) + '\n')

def save_efficient(data, filepath): pickle.dump(data, filepath.open('wb'), protocol=pickle.HIGHEST_PROTOCOL)

# Network optimization with Fury headers
def create_fury_session():
    session = requests.Session(); retry = Retry(total=3, backoff_factor=1, status_forcelist=[429, 500, 502, 503, 504])
    adapter = HTTPAdapter(max_retries=retry, pool_connections=20, pool_maxsize=20); session.mount("http://", adapter); session.mount("https://", adapter)
    session.headers.update({'User-Agent': f'fury-client/{os.getenv("FURY_APP_VERSION", "unknown")}', 'X-Fury-Scope': os.getenv('FURY_SCOPE_NAME', 'unknown')})
    return session
```

## 5. Performance Anti-Patterns & Best Practices

```python
from itertools import chain; import logging; logger = logging.getLogger(__name__)

# ❌ String concatenation in loop → ✅ Use join
def build_log_bad(parts): result = ""; [result := result + str(part) + " | " for part in parts]; return result  # Inefficient
def build_log_good(parts): return " | ".join(str(part) for part in parts)  # Efficient

# ❌ List concatenation → ✅ Use itertools.chain
def combine_bad(lists): result = []; [result.extend(lst) for lst in lists]; return result  # Creates multiple lists
def combine_good(lists): return list(chain.from_iterable(lists))  # Single operation

# ❌ Excessive logging hitting quotas → ✅ Proper levels with Fury scope awareness
def log_bad(): [print(f"Debug {i}") for i in range(10000)]  # Hits Fury quota
def log_good(): logger.debug("Debug info"); logger.info("Business logic"); logger.error("Critical errors")  # Proper levels

# ❌ Manual timing → ✅ Use Fury observability sidecar
def measure_bad(): start = time.time(); make_service_call(); return time.time() - start  # Ignores Fury metrics
def measure_good(): 
    with FuryMetrics().track_time('service_call'): return make_service_call()  # Uses Fury observability
```

## 6. Benchmarking & Production Monitoring

```python
# Performance testing with Fury scope tracking
def benchmark_function(func, *args, iterations=1000, **kwargs):
    times = [timeit.timeit(lambda: func(*args, **kwargs), number=1) for _ in range(iterations)]
    return {'scope': os.getenv('FURY_SCOPE_NAME', 'unknown'), 'function': func.__name__, 'mean': statistics.mean(times), 'p95': sorted(times)[int(0.95 * len(times))]}

class FuryTimer:
    def __init__(self, operation): self.operation, self.scope = operation, os.getenv('FURY_SCOPE_NAME', 'unknown')
    def __enter__(self): self.start = timeit.default_timer(); return self
    def __exit__(self, *args): logger.info(f"Scope: {self.scope}, Op: {self.operation}, Duration: {timeit.default_timer() - self.start:.4f}s")

# Production monitoring with Fury scope awareness
class PerformanceMonitor:
    def __init__(self, interval=60): self.interval, self.scope, self.running = interval, os.getenv('FURY_SCOPE_NAME', 'unknown'), False
    def start(self): self.running = True; threading.Thread(target=self._monitor).start()
    def _monitor(self):
        while self.running: cpu, memory = psutil.cpu_percent(), psutil.virtual_memory().percent; logger.info(f"Scope {self.scope} - CPU: {cpu}%, Memory: {memory}%"); time.sleep(self.interval)
    def stop(self): self.running = False
```

## 7. Fury-Specific Performance Patterns

### ✅ Required Optimizations
- **Profiling**: Use `FuryProfiler` with scope-aware output for production debugging
- **Memory Management**: Generators for large datasets, `__slots__` for frequent objects, tracemalloc for monitoring
- **Caching**: LRU cache for config/static data, TTL cache for dynamic data with Fury scope context
- **I/O Optimization**: Batched writes, pickle for binary data, connection pooling for network calls
- **Observability**: New Relic traces, Datadog metrics, OpenTelemetry spans with Fury scope attributes
- **Data Structures**: deque for queues, defaultdict for grouping, NumPy for numerical computations

### ❌ Performance Anti-Patterns
- **String Operations**: Never concatenate in loops, use join() for multiple strings
- **List Operations**: Avoid += in loops, use itertools.chain for combining lists
- **Memory Leaks**: Don't ignore generators for large data, avoid unnecessary object retention
- **Logging Abuse**: Don't use print() or excessive debug logging (hits Fury quotas)
- **Network Issues**: Don't ignore connection pooling, retry strategies, or proper headers
- **Monitoring Gaps**: Don't skip Fury observability integration, manual timing over sidecar metrics

### Performance Decision Matrix
```python
# Small data (<1K items): List comprehensions, simple loops, basic caching
# Medium data (1K-100K): Generators, NumPy operations, TTL caching, batched I/O
# Large data (>100K): Streaming generators, memory mapping, distributed caching, async I/O
# Real-time: Connection pooling, pre-warmed caches, optimized data structures
# Batch processing: Memory-efficient generators, parallel processing, optimized serialization
```

### Fury Environment Optimization
```python
# Environment-aware performance tuning
FURY_SCOPE = os.getenv('FURY_SCOPE_NAME', 'unknown')
FURY_ENV = os.getenv('FURY_ENVIRONMENT', 'dev')  
FURY_VERSION = os.getenv('FURY_APP_VERSION', 'unknown')

# Performance configuration per environment
PERF_CONFIG = {
    'dev': {'cache_ttl': 60, 'pool_size': 5, 'batch_size': 100},
    'staging': {'cache_ttl': 300, 'pool_size': 10, 'batch_size': 500}, 
    'prod': {'cache_ttl': 600, 'pool_size': 20, 'batch_size': 1000}
}
config = PERF_CONFIG.get(FURY_ENV, PERF_CONFIG['dev'])

# Usage: session = create_fury_session(); cache = TTLCache(ttl=config['cache_ttl'])
```

---

## Cross-References
- **performance.md** - Common performance guidelines across languages
- **python-coding.md** - Python coding best practices and patterns
- **python-observability.md** - Fury observability and monitoring integration
