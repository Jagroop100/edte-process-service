
CREATE CONSTRAINT unique_actor_urn IF NOT EXISTS
FOR (a:Actor)
REQUIRE a.urn IS UNIQUE;

CREATE CONSTRAINT unique_system_urn IF NOT EXISTS
FOR (s:System)
REQUIRE s.urn IS UNIQUE;

CREATE CONSTRAINT unique_resource_urn IF NOT EXISTS
FOR (r:Resource)
REQUIRE r.urn IS UNIQUE;

CREATE CONSTRAINT unique_process_step_urn IF NOT EXISTS
FOR (p:ProcessStep)
REQUIRE p.urn IS UNIQUE;

CREATE INDEX process_step_timestamp IF NOT EXISTS
FOR (p:ProcessStep)
ON (p.timestamp);

CREATE INDEX process_step_trace_id IF NOT EXISTS
FOR (p:ProcessStep)
ON (p.trace_id);
