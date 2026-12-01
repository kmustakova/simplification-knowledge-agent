import csv
from rdflib import Graph, Namespace, Literal, RDF, RDFS

TS = Namespace("https://example.org/text-simplification#")
g = Graph().parse("base.ttl", format="turtle")

with open("corpus.csv", encoding="utf-8-sig", newline="") as f:
    corpus = list(csv.DictReader(f))

# создаем экземпляры утверждений
statements = {}
for row in corpus:
    node = TS[row["id"]]
    statements[row["id"]] = node
    g.add((node, RDF.type, TS[row["тип"]]))
    g.add((node, RDFS.label, Literal(row["название"], lang="ru")))
    g.add((node, TS.statementText, Literal(row["формулировка"])))
    g.add((node, TS.sourceLocator, Literal(row["источник"])))
    pub_id = row["источник"].split(";")[0].strip()
    g.add((node, TS.sourcePublication, TS[pub_id]))

# связи между утверждениями
for row in corpus:
    node = statements[row["id"]]
    for dep in row["зависит_от"].split(";"):
        if dep.strip():
            g.add((node, TS.dependsOn, statements[dep.strip()]))

g.serialize(destination="ontology.ttl", format="turtle")
print("Троек:", len(g))