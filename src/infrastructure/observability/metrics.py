"""
Infrastructure: Metrics Collector
Collects and tracks application metrics.
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List


@dataclass
class MetricPoint:
    """Single metric data point."""
    timestamp: datetime
    value: float
    labels: Dict[str, str] = field(default_factory=dict)


class MetricsCollector:
    """
    Metrics collector for monitoring application performance.
    Tracks counters, gauges, and histograms.
    """
    
    def __init__(self):
        """Initialize metrics collector."""
        self._counters: Dict[str, float] = {}
        self._gauges: Dict[str, float] = {}
        self._histograms: Dict[str, List[MetricPoint]] = {}
    
    def increment_counter(self, name: str, value: float = 1.0, **labels) -> None:
        """Increment a counter metric."""
        key = self._make_key(name, labels)
        self._counters[key] = self._counters.get(key, 0) + value
    
    def set_gauge(self, name: str, value: float, **labels) -> None:
        """Set a gauge metric."""
        key = self._make_key(name, labels)
        self._gauges[key] = value
    
    def record_histogram(self, name: str, value: float, **labels) -> None:
        """Record a histogram value."""
        key = self._make_key(name, labels)
        if key not in self._histograms:
            self._histograms[key] = []
        
        point = MetricPoint(
            timestamp=datetime.utcnow(),
            value=value,
            labels=labels,
        )
        self._histograms[key].append(point)
        
        # Keep only last 1000 points per histogram
        if len(self._histograms[key]) > 1000:
            self._histograms[key] = self._histograms[key][-1000:]
    
    def get_counter(self, name: str, **labels) -> float:
        """Get counter value."""
        key = self._make_key(name, labels)
        return self._counters.get(key, 0)
    
    def get_gauge(self, name: str, **labels) -> float:
        """Get gauge value."""
        key = self._make_key(name, labels)
        return self._gauges.get(key, 0)
    
    def get_histogram_stats(self, name: str, **labels) -> Dict[str, float]:
        """Get histogram statistics."""
        key = self._make_key(name, labels)
        points = self._histograms.get(key, [])
        
        if not points:
            return {"count": 0, "sum": 0, "avg": 0, "min": 0, "max": 0}
        
        values = [p.value for p in points]
        return {
            "count": len(values),
            "sum": sum(values),
            "avg": sum(values) / len(values),
            "min": min(values),
            "max": max(values),
        }
    
    def get_all_metrics(self) -> Dict[str, any]:
        """Get all metrics."""
        return {
            "counters": dict(self._counters),
            "gauges": dict(self._gauges),
            "histograms": {
                name: self.get_histogram_stats(name.split(":")[0])
                for name in self._histograms.keys()
            },
        }
    
    def reset(self) -> None:
        """Reset all metrics."""
        self._counters.clear()
        self._gauges.clear()
        self._histograms.clear()
    
    def _make_key(self, name: str, labels: Dict[str, str]) -> str:
        """Create a unique key from name and labels."""
        if not labels:
            return name
        
        label_str = ",".join(f"{k}={v}" for k, v in sorted(labels.items()))
        return f"{name}:{label_str}"


# Global metrics instance
_metrics = MetricsCollector()


def get_metrics() -> MetricsCollector:
    """Get global metrics collector."""
    return _metrics
