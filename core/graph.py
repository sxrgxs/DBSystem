class CitationGraph:
    def __init__(self):
        self.adjacency = {}
        self.reverse_adjacency = {}

    def add_paper(self, paper_id, references):
        self.adjacency[paper_id] = references
        self.reverse_adjacency.setdefault(paper_id, [])
        for ref_id in references:
            self.reverse_adjacency.setdefault(ref_id, [])
            self.reverse_adjacency[ref_id].append(paper_id)

    def get_references(self, paper_id):
        return self.adjacency.get(paper_id, [])

    def get_citers(self, paper_id):
        return self.reverse_adjacency.get(paper_id, [])

    def citation_count(self, paper_id):
        return len(self.get_citers(paper_id))