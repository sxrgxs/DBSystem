from datetime import date
import heapq
from collections import deque
from statistics import median

class QueryEngine:
    def __init__(self, indexed_data, age_index, registration_index, friendship_graph):
        self.indexed_data = indexed_data
        self.age_index = age_index
        self.registration_index = registration_index
        self.friendship_graph = friendship_graph

    def search_by_id(self, user_id):
        return self.indexed_data.get(user_id)

    def search(self, query):
        query = query.strip().lower()
        if not query:
            return []
        results = []
        for entry in self.indexed_data.entry_set():
            user = entry.value
            if query in user["name"].lower():
                results.append((entry.key, user))
        return results

    def insert_user(self, user_id, user):
        if self.indexed_data.get(user_id) is not None:
            return False
        friends = list(user.get("friends", []))
        if len(friends) != len(set(friends)):
            raise ValueError("Duplicate friends")
        if user_id in friends:
            raise ValueError("A user cannot be friends with themselves")
        for friend_id in friends:
            if self.indexed_data.get(friend_id) is None:
                raise ValueError(f"Friend {friend_id} does not exist")

        new_user = {"name": user["name"], "age": user["age"], "registration_date": date.today().isoformat(), "friend_count": len(friends), "friends": friends}

        self.indexed_data.put(user_id, new_user)
        self.age_index.put((new_user["age"], user_id), user_id)
        self.registration_index.put((new_user["registration_date"], user_id), user_id)
        self.friendship_graph.add_user(user_id, friends)
        for friend_id in friends:
            friend = self.indexed_data.get(friend_id)
            friend["friends"].append(user_id)
            friend["friend_count"] = len(friend["friends"])
        return True

    def delete_user(self, user_id):
        user = self.indexed_data.get(user_id)
        if user is None:
            return None
        friends = self.friendship_graph.remove_user(user_id)
        for friend_id in friends:
            friend = self.indexed_data.get(friend_id)
            if user_id in friend["friends"]:
                friend["friends"].remove(user_id)
                friend["friend_count"] = len(friend["friends"])
        self.age_index.remove((user["age"], user_id))
        self.registration_index.remove((user["registration_date"], user_id))
        return self.indexed_data.remove(user_id)

    def modify_user(self, user_id, **changes):
        user = self.indexed_data.get(user_id)
        if user is None:
            return None
        allowed_fields = {"name", "age", "friends"}
        if not set(changes).issubset(allowed_fields):
            raise ValueError("Invalid fields for modification")
        new_friends = None

        if "friends" in changes:
            new_friends = list(changes["friends"])
            if len(new_friends) != len(set(new_friends)):
                raise ValueError("Duplicate friends")
            if user_id in new_friends:
                raise ValueError("A user cannot be friends with themselves")
            for friend_id in new_friends:
                if self.indexed_data.get(friend_id) is None:
                    raise ValueError(f"Friend {friend_id} does not exist")

        if "age" in changes:
            new_age = changes["age"]

            self.age_index.remove((user["age"], user_id))
            self.age_index.put((new_age, user_id), user_id)

        if new_friends is not None:
            old_friends = list(user["friends"])
            self.friendship_graph.update_friends(user_id, new_friends)
            for friend_id in old_friends:
                if friend_id not in new_friends:
                    friend = self.indexed_data.get(friend_id)
                    friend["friends"].remove(user_id)
                    friend["friend_count"] = len(friend["friends"])
            for friend_id in new_friends:
                if friend_id not in old_friends:
                    friend = self.indexed_data.get(friend_id)
                    friend["friends"].append(user_id)
                    friend["friend_count"] = len(friend["friends"])
            user["friends"] = new_friends
            user["friend_count"] = len(new_friends)

        for field, value in changes.items():
            if field != "friends":
                user[field] = value
        return user

    def search_by_age(self, min_age, max_age):
        if min_age > max_age:
            return []
        entries = self.age_index.sub_map((min_age, -1), (max_age + 1, -1))
        return [(entry.value, self.indexed_data.get(entry.value)) for entry in entries]

    def search_by_registration_date(self, start_date, end_date):
        if start_date > end_date:
            return []
        entries = self.registration_index.sub_map((start_date, -1), (end_date, 2**128))
        return [(entry.value, self.indexed_data.get(entry.value)) for entry in entries]

    def add_friend(self, user_id, friend_id):
        user = self.indexed_data.get(user_id)
        friend = self.indexed_data.get(friend_id)
        if user is None or friend is None:
            return False
        if user_id == friend_id:
            raise ValueError("A user cannot be friends with themselves")
        if friend_id in user["friends"]:
            return False
        self.friendship_graph.add_friend(user_id, friend_id)
        user["friends"].append(friend_id)
        friend["friends"].append(user_id)
        user["friend_count"] = len(user["friends"])
        friend["friend_count"] = len(friend["friends"])
        return True

    def remove_friend(self, user_id, friend_id):
        user = self.indexed_data.get(user_id)
        friend = self.indexed_data.get(friend_id)
        if user is None or friend is None:
            return False
        if friend_id not in user["friends"]:
            return False
        self.friendship_graph.remove_friend(user_id, friend_id)
        user["friends"].remove(friend_id)
        friend["friends"].remove(user_id)
        user["friend_count"] = len(user["friends"])
        friend["friend_count"] = len(friend["friends"])
        return True

    def get_friends(self, user_id):
        return [(friend_id, self.indexed_data.get(friend_id)) for friend_id in self.friendship_graph.get_friends(user_id)]

    def get_friend_count(self, user_id):
        return self.friendship_graph.friend_count(user_id)

    def top_k_users(self, k, field="friend_count"):
        if k < 0:
            raise ValueError("K cannot be negative")
        if field not in {"age", "friend_count"}:
            raise ValueError("Invalid field")
        if field == "age":
            results = []
            entry = self.age_index.last_entry
            while entry is not None and len(results) < k:
                user_id = entry.value
                results.append((user_id, self.indexed_data.get(user_id)))
                entry = self.age_index.lower_entry(entry.key)
            return results
        users = ((entry.key, entry.value) for entry in self.indexed_data.entry_set())
        return heapq.nlargest(k, users, key=lambda item: item[1]["friend_count"])

    def bfs_traversal(self, start_user_id):
        if self.indexed_data.get(start_user_id) is None:
            return None
        color = {}
        distance = {}
        predecessor = {}
        for entry in self.indexed_data.entry_set():
            user_id = entry.key
            color[user_id] = "WHITE"
            distance[user_id] = float("inf")
            predecessor[user_id] = None
        color[start_user_id] = "GRAY"
        distance[start_user_id] = 0
        queue = deque([start_user_id])
        order = []
        while queue:
            u = queue.popleft()
            order.append(u)
            for v in self.friendship_graph.get_friends(u):
                if color[v] == "WHITE":
                    color[v] = "GRAY"
                    distance[v] = distance[u] + 1
                    predecessor[v] = u
                    queue.append(v)
            color[u] = "BLACK"
        return {"order": order, "color": color, "distance": distance, "predecessor": predecessor}

    def shortest_path(self, start_user_id, end_user_id):
        if self.indexed_data.get(end_user_id) is None:
            return None
        result = self.bfs_traversal(start_user_id)
        if result is None:
            return None
        if result["distance"][end_user_id] == float("inf"):
            return None
        path = []
        current = end_user_id
        while current is not None:
            path.append(current)
            current = result["predecessor"][current]
        return path[::-1]

    def are_connected(self, user_id, friend_id):
        return self.shortest_path(user_id, friend_id) is not None

    def connected_components(self):
        color = {entry.key: "WHITE" for entry in self.indexed_data.entry_set()}
        components = []
        for start_id in color:
            if color[start_id] != "WHITE":
                continue
            component = []
            queue = deque([start_id])
            color[start_id] = "GRAY"
            while queue:
                u = queue.popleft()
                component.append(u)
                for v in self.friendship_graph.get_friends(u):
                    if color[v] == "WHITE":
                        color[v] = "GRAY"
                        queue.append(v)
                color[u] = "BLACK"
            components.append(component)
        return components

    def get_statistics(self, field):
        if field not in {"age", "friend_count"}:
            raise ValueError("Invalid field")
        values = [entry.value[field] for entry in self.indexed_data.entry_set()]
        if not values:
            return None
        return {"min": min(values), "max": max(values), "average": sum(values) / len(values), "median": median(values)}