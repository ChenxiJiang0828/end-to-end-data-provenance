# Neo4j Browser queries (recipes)

## Traceability: dataset -> trainrun -> modelversion
MATCH p=(d:DatasetVersion)<-[:GENERATED]-(:TrainRun)-[:GENERATED]->(m:ModelVersion) RETURN p;

## Narrative claims about a model
MATCH (c:Claim)-[:ABOUT]->(m:ModelVersion) RETURN c,m;
