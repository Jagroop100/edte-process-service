
from collections import Counter
from datetime import timezone

from src.graph.repository import GraphRepository


class ProcessService:

    def __init__(self, repository=None):
        self.repository = repository or GraphRepository()

    def ingest_events(self, events):

        sorted_events = sorted(
            events,
            key=lambda event: (
                event.timestamp,
                event.step_index
                if event.step_index is not None
                else -1
            )
        )

        prepared_events = []

        for index, event in enumerate(sorted_events):

            timestamp = event.timestamp.astimezone(
                timezone.utc
            ).isoformat()

            step_urn = (
                f"urn:step:{event.trace_id}:{index}"
            )

            prepared_events.append({
                "actor_urn": event.actor_urn,
                "system_urn": event.system_urn,
                "resource_urn": event.resource_urn,
                "operation": (
                    event.operation.value
                    if event.operation else None
                ),
                "trace_id": event.trace_id,
                "timestamp": timestamp,
                "action": event.action,
                "duration_ms": event.duration_ms,
                "step_index": index,
                "step_urn": step_urn
            })

        self.repository.store_events(
            prepared_events
        )

        return {
            "message": "Events ingested successfully",
            "total_events": len(prepared_events),
            "trace_id": (
                prepared_events[0]["trace_id"]
                if prepared_events else None
            )
        }

    def reconstruct_trace(self, trace_id):

        steps = self.repository.get_trace(trace_id)

        return {
            "trace_id": trace_id,
            "total_steps": len(steps),
            "steps": steps
        }

    def detect_loops(self, trace_id):

        steps = self.repository.get_trace(trace_id)

        actions = [
            step["action"]
            for step in steps
        ]

        counts = Counter(actions)

        repeated_actions = [
            {
                "action": action,
                "occurrences": count
            }
            for action, count in counts.items()
            if count > 1
        ]

        return {
            "trace_id": trace_id,
            "loops_detected": len(repeated_actions),
            "repeated_actions": repeated_actions
        }

    def detect_bottlenecks(self, trace_id):

        steps = self.repository.get_trace(trace_id)

        if not steps:
            return {
                "trace_id": trace_id,
                "bottlenecks": []
            }

        durations = [
            step["duration_ms"]
            for step in steps
        ]

        average_duration = sum(durations) / len(durations)

        bottlenecks = []

        for step in steps:

            if step["duration_ms"] > average_duration * 1.5:

                bottlenecks.append({
                    "action": step["action"],
                    "duration_ms": step["duration_ms"],
                    "average_duration_ms": round(
                        average_duration, 2
                    ),
                    "reason": "Execution time is above 1.5 times the average"
                })

        return {
            "trace_id": trace_id,
            "average_duration_ms": round(
                average_duration, 2
            ),
            "bottlenecks": bottlenecks
        }

    def close(self):
        self.repository.close()
