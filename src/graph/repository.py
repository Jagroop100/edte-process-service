
from neo4j import GraphDatabase

from src.config import settings


class GraphRepository:

    def __init__(self):
        self.driver = GraphDatabase.driver(
            settings.neo4j_uri,
            auth=(
                settings.neo4j_user,
                settings.neo4j_password
            )
        )

    def verify_connection(self):
        self.driver.verify_connectivity()
        return True

    def close(self):
        self.driver.close()

    def create_constraints(self):
        queries = [
            """
            CREATE CONSTRAINT unique_actor_urn IF NOT EXISTS
            FOR (a:Actor)
            REQUIRE a.urn IS UNIQUE
            """,
            """
            CREATE CONSTRAINT unique_system_urn IF NOT EXISTS
            FOR (s:System)
            REQUIRE s.urn IS UNIQUE
            """,
            """
            CREATE CONSTRAINT unique_resource_urn IF NOT EXISTS
            FOR (r:Resource)
            REQUIRE r.urn IS UNIQUE
            """,
            """
            CREATE CONSTRAINT unique_step_urn IF NOT EXISTS
            FOR (p:ProcessStep)
            REQUIRE p.urn IS UNIQUE
            """
        ]

        with self.driver.session(
            database=settings.neo4j_database
        ) as session:
            for query in queries:
                session.run(query)

    @staticmethod
    def _store_event(tx, event):

        tx.run(
            """
            MERGE (a:Actor {urn: $actor_urn})
            MERGE (s:System {urn: $system_urn})

            MERGE (p:ProcessStep {urn: $step_urn})

            SET p.trace_id = $trace_id,
                p.timestamp = $timestamp,
                p.action = $action,
                p.duration_ms = $duration_ms,
                p.step_index = $step_index

            MERGE (a)-[:PERFORMED]->(p)
            MERGE (p)-[:EXECUTES_ON]->(s)
            """,
            **event
        )

        if event["resource_urn"]:

            tx.run(
                """
                MERGE (r:Resource {urn: $resource_urn})
                WITH r

                MATCH (p:ProcessStep {urn: $step_urn})

                MERGE (p)-[:ACCESSES]->(r)
                """,
                resource_urn=event["resource_urn"],
                step_urn=event["step_urn"]
            ) if event["operation"] == "ACCESSES" else tx.run(
                """
                MERGE (r:Resource {urn: $resource_urn})
                WITH r

                MATCH (p:ProcessStep {urn: $step_urn})

                MERGE (p)-[:MUTATES]->(r)
                """,
                resource_urn=event["resource_urn"],
                step_urn=event["step_urn"]
            )

    def store_events(self, events):

        with self.driver.session(
            database=settings.neo4j_database
        ) as session:

            session.execute_write(
                lambda tx: [
                    self._store_event(tx, event)
                    for event in events
                ]
            )

            for previous, current in zip(
                events,
                events[1:]
            ):
                session.run(
                    """
                    MATCH (a:ProcessStep {urn: $previous})
                    MATCH (b:ProcessStep {urn: $current})
                    MERGE (a)-[:PRECEDES]->(b)
                    """,
                    previous=previous["step_urn"],
                    current=current["step_urn"]
                )

    def get_trace(self, trace_id):
        
        query = """
        MATCH (p:ProcessStep {trace_id: $trace_id})
        RETURN p.urn AS urn,
               p.action AS action,
               p.timestamp AS timestamp,
               p.duration_ms AS duration_ms,
               p.step_index AS step_index
        ORDER BY p.step_index
        """

        with self.driver.session(
            database=settings.neo4j_database
        ) as session:

            result = session.run(
                query,
                trace_id=trace_id
            )

            return [record.data() for record in result]

    def get_all_steps(self):

        query = """
        MATCH (p:ProcessStep)
        RETURN p.trace_id AS trace_id,
               p.action AS action,
               p.duration_ms AS duration_ms
        """

        with self.driver.session(
            database=settings.neo4j_database
        ) as session:

            return [
                record.data()
                for record in session.run(query)
            ]
