import random
from faker import Faker
import uuid
import json

fake = Faker()

rows = 1_000_000
data = list()

for i in range(rows):
    data.append({'user_id': str(uuid.uuid4()), 'name': fake.name(),
        'age': random.randint(18, 80),
        'registration_date': str(fake.date_between(start_date="-10y", end_date="today")),
        'friend_count': 0, 'friends': []})

for i, user in enumerate(data):
    count = random.randint(0, 30)
    selected = random.sample(range(rows - 1), count)
    for index in selected:
        if index >= i:
            index += 1
        friend_id = data[index]['user_id']
        if friend_id in user['friends']:
            continue

        user['friends'].append(friend_id)
        data[index]['friends'].append(user['user_id'])

for user in data:
    user['friend_count'] = len(user['friends'])

with open("dataset.json", "w") as file:
    json.dump(data, file, indent=None)