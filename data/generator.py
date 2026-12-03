import random
from faker import Faker
import uuid
import pandas as pd

fake = Faker('hy_AM')

ROWS = 1_000_000
DATA = list()
VERYSOPHISTICATEDWORDS = ['Eigenvalue', 'Isomorphism', 'Homeomorphism', 'Manifold',
                          'Convergence', 'Bijectivity', 'Tensor','Stochasticity']
FIELDS = ['Linear Algebra','Abstract Algebra','Topology','Differential Geometry',
          'Mathematical Analysis','Set Theory','Tensor Calculus','Probability Theory',
          'Number Theory','Combinatorics', 'Graph Theory', 'Numerical Analysis', 'Optimization Theory',
          'Mathematical Logic', 'Differential Equations']

for i in range(ROWS):
    DATA.append({
        'paper_id': uuid.uuid4(),
        'title': fake.sentence(nb_words=8, ext_word_list=VERYSOPHISTICATEDWORDS),
        'author': fake.name(),
        'year': random.randint(1899, 2026),
        'field': fake.sentence(nb_words=1, ext_word_list=FIELDS),
        'citation_count': 0,
        'references': list()
    })

#for paper in DATA:
#    possible_references = [other for other in DATA if other['paper_id'] != paper['paper_id'] and other['year'] <= paper['year']]
#    count = random.randint(0, min(30, len(possible_references)))
#    paper['references'] = [ref['paper_id'] for ref in random.sample(possible_references, count)]

df = pd.DataFrame(DATA)
df.to_csv("dataset.csv", index=False, encoding="utf-8")