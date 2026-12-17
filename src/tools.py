import csv
from pathlib import Path
from rdflib import Graph, Namespace, Literal, URIRef, RDFS
from search_bm25 import BM25

ROOT = Path(__file__).resolve().parents[1]
TS = Namespace("https://example.org/text-simplification#")
with (ROOT / "kg/corpus.csv").open(encoding="utf-8-sig", newline="") as f:
    corpus = list(csv.DictReader(f))
rows = {r["id"]: r for r in corpus}
index = BM25([r["название"] + ". " + r["формулировка"] for r in corpus])
g = Graph().parse(ROOT / "kg/ontology.ttl", format="turtle")


def search_words(query: str, k: int = 5):
    # Поиск по словам. Возвращает ID, названия и оценки BM25
    return [{"id": corpus[i]["id"], "title": corpus[i]["название"], "score": round(s, 3)}
            for i, s in index.search(query, k=max(1, min(k, 5)))]


def get_statement(doc_id: str):
    # Полное утверждение с источником и прямыми зависимостями
    row = rows.get(doc_id)
    if row is None:
        return {"error": f"Утверждение {doc_id} не найдено"}
    return row


def short(value):
    if isinstance(value, URIRef):
        return str(value).rsplit("#", 1)[-1].rsplit("/", 1)[-1]
    return str(value)


def graph_links(entity_id: str):
    # Связи сущности в RDF-графе, для утверждений также транзитивные зависимости.
    node = TS[entity_id]
    if not any(g.triples((node, None, None))):
        return {"error": f"Сущность {entity_id} не найдена в графе"}
    outgoing = sorted([[short(p), short(o)] for p, o in g.predicate_objects(node) if isinstance(o, URIRef)])
    incoming = sorted([[short(s), short(p)] for s, p in g.subject_predicates(node) if isinstance(s, URIRef)])
    attributes = sorted([[short(p), str(o)] for p, o in g.predicate_objects(node) if isinstance(o, Literal)])
    result = {"id": entity_id, "outgoing": outgoing[:30],
              "incoming": incoming[:30], "attributes": attributes[:20],
              "truncated": len(outgoing) > 30 or len(incoming) > 30 or len(attributes) > 20}
    if entity_id in rows:
        q = """SELECT DISTINCT ?dep WHERE { ?node ts:dependsOn+ ?dep . }"""
        deps = sorted({short(r.dep) for r in g.query(q, initNs={"ts": TS}, initBindings={"node": node})})
        direct = {short(d) for d in g.objects(node, TS.dependsOn)}
        result["direct_dependencies"] = sorted(direct)
        result["indirect_dependencies"] = [d for d in deps if d not in direct and d != entity_id]
        result["dependency_titles"] = {d: rows[d]["название"] for d in deps if d in rows}
    return result
