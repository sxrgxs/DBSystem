from .indexing import AVLTreeMap
from .graph import CitationGraph
import uuid
import json

indexed_data = AVLTreeMap()
year_index = AVLTreeMap()
citation_index = AVLTreeMap()
citation_graph = CitationGraph()

with open("data/dataset.json", "r") as file:
    data = json.load(file)

items = []
year_items = []
citation_items = []

for row in data:
    paper_id = uuid.UUID(row["paper_id"]).int
    references = [uuid.UUID(ref).int for ref in row["references"]]

    paper = {"title": row["title"], "author": row["author"],
             "year": row["year"], "field": row["field"],
             "citation_count": row["citation_count"], "references": references}

    items.append((paper_id, paper))
    year_items.append(((paper["year"], paper_id), paper_id))
    citation_items.append(((paper["citation_count"], paper_id), paper_id))
    citation_graph.add_paper(paper_id, references)

indexed_data.bulk_load(items)
year_index.bulk_load(year_items)
citation_index.bulk_load(citation_items)