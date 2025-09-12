"""
Performance Monitoring and Context Effectiveness Tracking
Tracks how context engineering affects development productivity and AI assistance quality
"""

import json
import time
import asyncio
import logging
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
import statistics
from pathlib import Path
import sqlite3
from contextlib import contextmanager

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class ContextInteraction:
    """Represents a single context-AI interaction"""
    session_id: str
    timestamp: datetime
    task_type: str
    context_size: int
    token_count: int
    prompt: str
    context_content: str
    ai_response: str
    response_quality_score: float
    educational_compliance_score: float
    relevance_score: float
    development_time_saved: Optional[float]
    user_satisfaction: Optional[int]  # 1-5 scale
    metadata: Dict[str, Any]

@dataclass
class PerformanceMetrics:
    """Aggregated performance metrics"""
    total_interactions: int
    average_context_size: float
    average_token_count: float
    average_quality_score: float
    average_compliance_score: float
    average_relevance_score: float
    average_time_saved: Optional[float]
    average_user_satisfaction: Optional[float]
    context_efficiency_ratio: float
    cache_hit_rate: float
    compression_ratio: float

@dataclass
class ContextEffectivenessReport:
    """Comprehensive effectiveness report"""
    period_start: datetime
    period_end: datetime
    metrics: PerformanceMetrics
    task_breakdown: Dict[str, PerformanceMetrics]
    trends: Dict[str, float]
    recommendations: List[str]
    alerts: List[str]

class ContextPerformanceMonitor:
    """
    Monitors and analyzes context engineering performance
    Tracks effectiveness across different task types and provides insights
    """

    def __init__(self, db_path: str = "contexts/data/performance.db"):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_database()

        # In-memory metrics for real-time tracking
        self.current_metrics = {}
        self.session_cache = {}

    def _init_database(self):
        """Initialize SQLite database for persistent storage"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS context_interactions (
                    session_id TEXT PRIMARY KEY,
                    timestamp TEXT NOT NULL,
                    task_type TEXT NOT NULL,
                    context_size INTEGER NOT NULL,
                    token_count INTEGER NOT NULL,
                    prompt TEXT NOT NULL,
                    context_content TEXT NOT NULL,
                    ai_response TEXT NOT NULL,
                    response_quality_score REAL NOT NULL,
                    educational_compliance_score REAL NOT NULL,
                    relevance_score REAL NOT NULL,
                    development_time_saved REAL,
                    user_satisfaction INTEGER,
                    metadata TEXT NOT NULL
                )
            """)

            conn.execute("""
                CREATE TABLE IF NOT EXISTS performance_snapshots (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    metrics TEXT NOT NULL,
                    period_days INTEGER NOT NULL
                )
            """)

            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_task_type ON context_interactions(task_type)
            """)
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_timestamp ON context_interactions(timestamp)
            """)

    @contextmanager
    def _get_db_connection(self):
        """Context manager for database connections"""
        conn = sqlite3.connect(self.db_path)
        try:
            yield conn
        finally:
            conn.close()

    async def track_interaction(self, interaction: ContextInteraction):
        """Track a context-AI interaction"""
        logger.info(f"Tracking interaction for session: {interaction.session_id}")

        # Store in database
        with self._get_db_connection() as conn:
            conn.execute("""
                INSERT OR REPLACE INTO context_interactions
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                interaction.session_id,
                interaction.timestamp.isoformat(),
                interaction.task_type,
                interaction.context_size,
                interaction.token_count,
                interaction.prompt,
                interaction.context_content,
                interaction.ai_response,
                interaction.response_quality_score,
                interaction.educational_compliance_score,
                interaction.relevance_score,
                interaction.development_time_saved,
                interaction.user_satisfaction,
                json.dumps(interaction.metadata)
            ))
            conn.commit()

        # Update real-time metrics
        self._update_realtime_metrics(interaction)

        # Check for alerts
        await self._check_alerts(interaction)

    def _update_realtime_metrics(self, interaction: ContextInteraction):
        """Update in-memory metrics for real-time tracking"""
        task_type = interaction.task_type

        if task_type not in self.current_metrics:
            self.current_metrics[task_type] = {
                'count': 0,
                'total_quality': 0.0,
                'total_compliance': 0.0,
                'total_relevance': 0.0,
                'total_context_size': 0,
                'total_token_count': 0,
                'total_time_saved': 0.0,
                'satisfaction_scores': []
            }

        metrics = self.current_metrics[task_type]
        metrics['count'] += 1
        metrics['total_quality'] += interaction.response_quality_score
        metrics['total_compliance'] += interaction.educational_compliance_score
        metrics['total_relevance'] += interaction.relevance_score
        metrics['total_context_size'] += interaction.context_size
        metrics['total_token_count'] += interaction.token_count

        if interaction.development_time_saved:
            metrics['total_time_saved'] += interaction.development_time_saved

        if interaction.user_satisfaction:
            metrics['satisfaction_scores'].append(interaction.user_satisfaction)

    async def _check_alerts(self, interaction: ContextInteraction):
        """Check for performance alerts that require attention"""
        alerts = []

        # Quality score alert
        if interaction.response_quality_score < 0.7:
            alerts.append(f"Low quality score ({interaction.response_quality_score:.2f}) for {interaction.task_type}")

        # Compliance alert
        if interaction.educational_compliance_score < 0.95:
            alerts.append(f"Compliance issue ({interaction.educational_compliance_score:.2f}) for {interaction.task_type}")

        # Token efficiency alert
        token_efficiency = interaction.context_size / max(interaction.token_count * 4, 1)
        if token_efficiency < 0.8:
            alerts.append(f"Poor token efficiency ({token_efficiency:.2f}) for session {interaction.session_id}")

        if alerts:
            logger.warning(f"Performance alerts: {alerts}")
            # Could send notifications, log to monitoring system, etc.

    async def generate_report(self, days: int = 7) -> ContextEffectivenessReport:
        """Generate comprehensive effectiveness report"""
        logger.info(f"Generating performance report for last {days} days")

        period_end = datetime.now()
        period_start = period_end - timedelta(days=days)

        # Fetch data from database
        interactions = self._fetch_interactions(period_start, period_end)

        if not interactions:
            return self._create_empty_report(period_start, period_end)

        # Calculate overall metrics
        overall_metrics = self._calculate_metrics(interactions)

        # Calculate task-specific metrics
        task_breakdown = {}
        for task_type in set(i.task_type for i in interactions):
            task_interactions = [i for i in interactions if i.task_type == task_type]
            task_breakdown[task_type] = self._calculate_metrics(task_interactions)

        # Calculate trends
        trends = await self._calculate_trends(days)

        # Generate recommendations
        recommendations = self._generate_recommendations(overall_metrics, task_breakdown)

        # Generate alerts
        alerts = self._generate_alerts(overall_metrics, task_breakdown)

        return ContextEffectivenessReport(
            period_start=period_start,
            period_end=period_end,
            metrics=overall_metrics,
            task_breakdown=task_breakdown,
            trends=trends,
            recommendations=recommendations,
            alerts=alerts
        )

    def _fetch_interactions(self, start_date: datetime, end_date: datetime) -> List[ContextInteraction]:
        """Fetch interactions from database within date range"""
        interactions = []

        with self._get_db_connection() as conn:
            cursor = conn.execute("""
                SELECT * FROM context_interactions
                WHERE timestamp BETWEEN ? AND ?
                ORDER BY timestamp DESC
            """, (start_date.isoformat(), end_date.isoformat()))

            for row in cursor.fetchall():
                interactions.append(ContextInteraction(
                    session_id=row[0],
                    timestamp=datetime.fromisoformat(row[1]),
                    task_type=row[2],
                    context_size=row[3],
                    token_count=row[4],
                    prompt=row[5],
                    context_content=row[6],
                    ai_response=row[7],
                    response_quality_score=row[8],
                    educational_compliance_score=row[9],
                    relevance_score=row[10],
                    development_time_saved=row[11],
                    user_satisfaction=row[12],
                    metadata=json.loads(row[13])
                ))

        return interactions

    def _calculate_metrics(self, interactions: List[ContextInteraction]) -> PerformanceMetrics:
        """Calculate performance metrics from interactions"""
        if not interactions:
            return PerformanceMetrics(
                total_interactions=0,
                average_context_size=0.0,
                average_token_count=0.0,
                average_quality_score=0.0,
                average_compliance_score=0.0,
                average_relevance_score=0.0,
                average_time_saved=None,
                average_user_satisfaction=None,
                context_efficiency_ratio=0.0,
                cache_hit_rate=0.0,
                compression_ratio=0.0
            )

        context_sizes = [i.context_size for i in interactions]
        token_counts = [i.token_count for i in interactions]
        quality_scores = [i.response_quality_score for i in interactions]
        compliance_scores = [i.educational_compliance_score for i in interactions]
        relevance_scores = [i.relevance_score for i in interactions]

        time_saved_values = [i.development_time_saved for i in interactions if i.development_time_saved]
        satisfaction_values = [i.user_satisfaction for i in interactions if i.user_satisfaction]

        # Calculate efficiency metrics
        total_context_chars = sum(context_sizes)
        total_tokens_used = sum(token_counts)
        context_efficiency_ratio = total_context_chars / max(total_tokens_used * 4, 1)

        return PerformanceMetrics(
            total_interactions=len(interactions),
            average_context_size=statistics.mean(context_sizes),
            average_token_count=statistics.mean(token_counts),
            average_quality_score=statistics.mean(quality_scores),
            average_compliance_score=statistics.mean(compliance_scores),
            average_relevance_score=statistics.mean(relevance_scores),
            average_time_saved=statistics.mean(time_saved_values) if time_saved_values else None,
            average_user_satisfaction=statistics.mean(satisfaction_values) if satisfaction_values else None,
            context_efficiency_ratio=context_efficiency_ratio,
            cache_hit_rate=self._calculate_cache_hit_rate(interactions),
            compression_ratio=self._calculate_compression_ratio(interactions)
        )

    def _calculate_cache_hit_rate(self, interactions: List[ContextInteraction]) -> float:
        """Calculate cache hit rate from metadata"""
        cache_hits = sum(1 for i in interactions
                        if i.metadata.get('cache_hit', False))
        return cache_hits / max(len(interactions), 1)

    def _calculate_compression_ratio(self, interactions: List[ContextInteraction]) -> float:
        """Calculate average compression ratio"""
        ratios = []
        for interaction in interactions:
            original_size = interaction.metadata.get('original_context_size', interaction.context_size)
            compressed_size = interaction.context_size
            if original_size > 0:
                ratios.append(original_size / compressed_size)

        return statistics.mean(ratios) if ratios else 1.0

    async def _calculate_trends(self, days: int) -> Dict[str, float]:
        """Calculate performance trends over time"""
        trends = {}

        # Compare current period with previous period
        current_period_end = datetime.now()
        current_period_start = current_period_end - timedelta(days=days)
        previous_period_end = current_period_start
        previous_period_start = previous_period_end - timedelta(days=days)

        current_interactions = self._fetch_interactions(current_period_start, current_period_end)
        previous_interactions = self._fetch_interactions(previous_period_start, previous_period_end)

        if current_interactions and previous_interactions:
            current_metrics = self._calculate_metrics(current_interactions)
            previous_metrics = self._calculate_metrics(previous_interactions)

            trends = {
                'quality_score_change': current_metrics.average_quality_score - previous_metrics.average_quality_score,
                'compliance_score_change': current_metrics.average_compliance_score - previous_metrics.average_compliance_score,
                'efficiency_change': current_metrics.context_efficiency_ratio - previous_metrics.context_efficiency_ratio,
                'interaction_volume_change': len(current_interactions) - len(previous_interactions)
            }

        return trends

    def _generate_recommendations(self, overall: PerformanceMetrics,
                                task_breakdown: Dict[str, PerformanceMetrics]) -> List[str]:
        """Generate improvement recommendations based on metrics"""
        recommendations = []

        # Quality recommendations
        if overall.average_quality_score < 0.85:
            recommendations.append("Improve context quality - consider adding more specific technical details")

        # Compliance recommendations
        if overall.average_compliance_score < 0.95:
            recommendations.append("Strengthen educational compliance - ensure NCERT guidelines are prominently featured")

        # Efficiency recommendations
        if overall.context_efficiency_ratio < 0.8:
            recommendations.append("Optimize token usage - compress context or reduce non-essential information")

        # Task-specific recommendations
        for task_type, metrics in task_breakdown.items():
            if metrics.average_quality_score < 0.8:
                recommendations.append(f"Focus on {task_type} context quality - current score: {metrics.average_quality_score:.2f}")

        # Volume recommendations
        if overall.total_interactions < 10:
            recommendations.append("Increase monitoring volume for more reliable metrics")

        return recommendations

    def _generate_alerts(self, overall: PerformanceMetrics,
                        task_breakdown: Dict[str, PerformanceMetrics]) -> List[str]:
        """Generate alerts for critical issues"""
        alerts = []

        # Critical quality alerts
        if overall.average_quality_score < 0.7:
            alerts.append("CRITICAL: Overall quality score below acceptable threshold")

        # Critical compliance alerts
        if overall.average_compliance_score < 0.9:
            alerts.append("CRITICAL: Educational compliance below required standards")

        # Performance alerts
        if overall.context_efficiency_ratio < 0.5:
            alerts.append("WARNING: Poor context efficiency - review compression strategy")

        return alerts

    def _create_empty_report(self, start: datetime, end: datetime) -> ContextEffectivenessReport:
        """Create empty report when no data is available"""
        empty_metrics = PerformanceMetrics(
            total_interactions=0,
            average_context_size=0.0,
            average_token_count=0.0,
            average_quality_score=0.0,
            average_compliance_score=0.0,
            average_relevance_score=0.0,
            average_time_saved=None,
            average_user_satisfaction=None,
            context_efficiency_ratio=0.0,
            cache_hit_rate=0.0,
            compression_ratio=0.0
        )

        return ContextEffectivenessReport(
            period_start=start,
            period_end=end,
            metrics=empty_metrics,
            task_breakdown={},
            trends={},
            recommendations=["No data available - increase monitoring volume"],
            alerts=[]
        )

    async def export_report(self, report: ContextEffectivenessReport, format: str = "json") -> str:
        """Export report in specified format"""
        report_dict = {
            'period': {
                'start': report.period_start.isoformat(),
                'end': report.period_end.isoformat()
            },
            'metrics': asdict(report.metrics),
            'task_breakdown': {task: asdict(metrics) for task, metrics in report.task_breakdown.items()},
            'trends': report.trends,
            'recommendations': report.recommendations,
            'alerts': report.alerts
        }

        if format == "json":
            return json.dumps(report_dict, indent=2, default=str)
        else:
            # Could implement other formats like CSV, HTML, etc.
            return json.dumps(report_dict, default=str)

# Convenience functions
async def track_context_interaction(
    session_id: str,
    task_type: str,
    context: str,
    prompt: str,
    ai_response: str,
    quality_score: float,
    compliance_score: float,
    relevance_score: float,
    **kwargs
) -> None:
    """Convenience function to track a context interaction"""
    monitor = ContextPerformanceMonitor()

    interaction = ContextInteraction(
        session_id=session_id,
        timestamp=datetime.now(),
        task_type=task_type,
        context_size=len(context),
        token_count=len(context) // 4,  # Rough estimation
        prompt=prompt,
        context_content=context,
        ai_response=ai_response,
        response_quality_score=quality_score,
        educational_compliance_score=compliance_score,
        relevance_score=relevance_score,
        development_time_saved=kwargs.get('time_saved'),
        user_satisfaction=kwargs.get('satisfaction'),
        metadata=kwargs.get('metadata', {})
    )

    await monitor.track_interaction(interaction)

async def generate_performance_report(days: int = 7) -> ContextEffectivenessReport:
    """Convenience function to generate performance report"""
    monitor = ContextPerformanceMonitor()
    return await monitor.generate_report(days)

if __name__ == "__main__":
    # Example usage
    async def main():
        # Track some sample interactions
        await track_context_interaction(
            session_id="sample-001",
            task_type="translation",
            context="Sample context for translation task",
            prompt="Translate this educational content",
            ai_response="Translated content here",
            quality_score=0.9,
            compliance_score=0.95,
            relevance_score=0.85,
            time_saved=15.5,
            satisfaction=4,
            metadata={"cache_hit": False, "compression_ratio": 2.1}
        )

        # Generate report
        report = await generate_performance_report(days=7)
        print("Performance Report:")
        print(json.dumps(asdict(report), indent=2, default=str))

    asyncio.run(main())
