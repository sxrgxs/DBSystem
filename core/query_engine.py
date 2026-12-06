class QueryEngine:
    def __init__(self, indexed_data, year_index, citation_index, citation_graph):
        self.indexed_data = indexed_data
        self.year_index = year_index
        self.citation_index = citation_index
        self.citation_graph = citation_graph

    def search_by_id(self, paper_id):
        return self.indexed_data.get(paper_id)