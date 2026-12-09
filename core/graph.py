class FriendshipGraph:
    def __init__(self):
        self.adjacency = {}

    def add_user(self, user_id, friends):
        self.adjacency.setdefault(user_id, set())
        for friend_id in friends:
            self.add_friend(user_id, friend_id)

    def add_friend(self, user_id, friend_id):
        if user_id == friend_id:
            raise ValueError("A user cannot be friends with themselves")
        self.adjacency.setdefault(user_id, set())
        self.adjacency.setdefault(friend_id, set())
        self.adjacency[user_id].add(friend_id)
        self.adjacency[friend_id].add(user_id)

    def remove_friend(self, user_id, friend_id):
        self.adjacency.get(user_id, set()).discard(friend_id)
        self.adjacency.get(friend_id, set()).discard(user_id)

    def get_friends(self, user_id):
        return list(self.adjacency.get(user_id, set()))

    def friend_count(self, user_id):
        return len(self.adjacency.get(user_id, set()))

    def update_friends(self, user_id, friends):
        old_friends = self.adjacency[user_id].copy()
        new_friends = set(friends)
        if user_id in new_friends:
            raise ValueError("A user cannot be friends with themselves")
        for friend_id in old_friends - new_friends:
            self.remove_friend(user_id, friend_id)
        for friend_id in new_friends - old_friends:
            self.add_friend(user_id, friend_id)

    def remove_user(self, user_id):
        friends = self.adjacency.pop(user_id, set())
        for friend_id in friends:
            self.adjacency[friend_id].discard(user_id)
        return list(friends)

    def bulk_load(self, items):
        self.adjacency = {user_id: set(friends) for user_id, friends in items}
        for user_id, friends in items:
            for friend_id in friends:
                self.adjacency.setdefault(friend_id, set()).add(user_id)