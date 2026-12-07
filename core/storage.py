from .indexing import AVLTreeMap
from .graph import FriendshipGraph
import uuid
import json

indexed_data = AVLTreeMap()
age_index = AVLTreeMap()
registration_index = AVLTreeMap()
friendship_graph = FriendshipGraph()

with open("data/dataset.json", "r") as file:
    data = json.load(file)

items = []
age_items = []
registration_items = []

for row in data:
    user_id = uuid.UUID(row["user_id"]).int
    friends = [uuid.UUID(friend).int for friend in row["friends"]]

    user = {
        "name": row["name"],
        "age": row["age"],
        "registration_date": row["registration_date"],
        "friend_count": row["friend_count"],
        "friends": friends
    }

    items.append((user_id, user))
    age_items.append(((user["age"], user_id), user_id))
    registration_items.append(((user["registration_date"], user_id), user_id))
    friendship_graph.add_user(user_id, friends)

indexed_data.bulk_load(items)
age_index.bulk_load(age_items)
registration_index.bulk_load(registration_items)