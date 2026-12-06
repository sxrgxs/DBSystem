import random
from faker import Faker
import uuid
import json

fake = Faker()

rows = 1_000_000
data = list()

with open("words.json", "r") as file:
    words = json.load(file)

for i in range(rows):
    data.append({'paper_id': str(uuid.uuid4()),
        'title': fake.sentence(nb_words=8, ext_word_list=words["sophisticated_words"]), 'author': fake.name(),
        'year': random.randint(1899, 2026), 'field': fake.sentence(nb_words=1, ext_word_list=words["fields"]),
        'citation_count': 0, 'references': []})

data.sort(key=lambda paper: paper['year'])

for i, paper in enumerate(data):
    count = random.randint(0, min(30, i))
    selected = random.sample(range(i), count)

    for index in selected:
        referenced_paper = data[index]
        paper['references'].append(referenced_paper['paper_id'])
        referenced_paper['citation_count'] += 1

with open("dataset.json", "w") as file:
    json.dump(data, file, indent=None)
