import unittest
from datetime import date
from core.indexing import AVLTreeMap
from core.graph import FriendshipGraph
from core.query_engine import QueryEngine

class TestQueryEngine(unittest.TestCase):
    def setUp(self):
        self.indexed_data = AVLTreeMap()
        self.age_index = AVLTreeMap()
        self.registration_index = AVLTreeMap()
        self.friendship_graph = FriendshipGraph()
        self.engine = QueryEngine(self.indexed_data,self.age_index,self.registration_index,self.friendship_graph)
        self.add_test_user(1, "Sargis Gevorgyan", 20, "2024-09-01")
        self.add_test_user(2, "Gevorg Mkhitaryan", 22, "2025-02-10")
        self.add_test_user(3, "Gagik Khalafyan", 20, "2025-06-15")

    def add_test_user(self, user_id, name, age, registration_date):
        user = {"name": name, "age": age, "registration_date": registration_date, "friend_count": 0, "friends": []}
        self.indexed_data.put(user_id, user)
        self.age_index.put((age, user_id), user_id)
        self.registration_index.put((registration_date, user_id), user_id)
        self.friendship_graph.add_user(user_id, [])

    def test_search_by_id(self):
        user = self.engine.search_by_id(1)
        self.assertEqual(user["name"], "Sargis Gevorgyan")
        self.assertEqual(user["age"], 20)
        self.assertIsNone(self.engine.search_by_id(100))

    def test_search_by_name(self):
        results = self.engine.search("gevorg")
        self.assertEqual(len(results), 2)
        self.assertEqual(results[0][0], 1)
        self.assertEqual(results[0][1]["name"], "Sargis Gevorgyan")
        self.assertEqual(self.engine.search("unknown"), [])

    def test_search_by_age(self):
        results = self.engine.search_by_age(20, 20)
        self.assertEqual({user_id for user_id, user in results},{1, 3})
        self.assertEqual(self.engine.search_by_age(40, 20), [])

    def test_search_by_registration_date(self):
        results = self.engine.search_by_registration_date("2025-01-01","2025-12-31")
        self.assertEqual({user_id for user_id, user in results},{2, 3})
        self.assertEqual(self.engine.search_by_registration_date("2026-01-01", "2025-01-01"),[])

    def test_insert_user(self):
        success = self.engine.insert_user(4, {"name": "David Petrosyan","age": 24,"friends": []})
        self.assertTrue(success)
        user = self.engine.search_by_id(4)
        self.assertEqual(user["name"], "David Petrosyan")
        self.assertEqual(user["age"], 24)
        self.assertEqual(user["registration_date"], date.today().isoformat())
        self.assertEqual(self.registration_index.get((date.today().isoformat(), 4)),4)
        self.assertFalse(self.engine.insert_user(4, {"name": "David Petrosyan", "age": 24, "friends": []}))

    def test_modify_user(self):
        user = self.engine.modify_user(1, name="Sargis G.",age=21)
        self.assertEqual(user["name"], "Sargis G.")
        self.assertEqual(user["age"], 21)
        self.assertIsNone(self.age_index.get((20, 1)))
        self.assertEqual(self.age_index.get((21, 1)), 1)
        self.assertEqual(user["registration_date"], "2024-09-01")
        with self.assertRaises(ValueError):
            self.engine.modify_user(1, registration_date="2026-01-01")
        self.assertIsNone(self.engine.modify_user(100, name="Unknown"))

    def test_add_and_remove_friend(self):
        self.assertTrue(self.engine.add_friend(1, 2))
        self.assertEqual({user_id for user_id, user in self.engine.get_friends(1)}, {2})
        self.assertEqual({user_id for user_id, user in self.engine.get_friends(2)}, {1})
        self.assertEqual(self.engine.get_friend_count(1), 1)
        self.assertEqual(self.engine.get_friend_count(2), 1)
        self.assertFalse(self.engine.add_friend(1, 2))
        self.assertFalse(self.engine.add_friend(1, 100))
        self.assertTrue(self.engine.remove_friend(1, 2))
        self.assertEqual(self.engine.get_friend_count(1), 0)
        self.assertEqual(self.engine.get_friend_count(2), 0)
        self.assertFalse(self.engine.remove_friend(1, 2))

    def test_friendship_with_self(self):
        with self.assertRaises(ValueError):
            self.engine.add_friend(1, 1)

    def test_delete_user(self):
        self.engine.add_friend(1, 2)
        deleted = self.engine.delete_user(1)
        self.assertEqual(deleted["name"], "Sargis Gevorgyan")
        self.assertIsNone(self.engine.search_by_id(1))
        self.assertEqual(self.engine.get_friend_count(2), 0)
        self.assertEqual(self.engine.get_friends(2), [])
        self.assertIsNone(self.age_index.get((20, 1)))
        self.assertIsNone(self.registration_index.get(("2024-09-01", 1)))
        self.assertIsNone(self.engine.delete_user(100))

if __name__ == "__main__":
    unittest.main()
