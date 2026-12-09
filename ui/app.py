import os
import sys
import unittest
import threading
from flask import Flask, render_template, request
from datetime import date
import uuid
import time
from core.query_engine import QueryEngine

app = Flask(__name__)

engine = None

class Waiter:
    def __init__(self, message="Loading database"):
        self.message = message
        self.running = False
        self.thread = None

    def animate(self):
        symbols = ["|", "/", "-", "\\"]
        i = 0
        while self.running:
            print(f"\r{self.message} {symbols[i % len(symbols)]}", end="", flush=True)
            i += 1
            time.sleep(0.1)

    def start(self):
        self.running = True
        self.thread = threading.Thread(target=self.animate, daemon=True)
        self.thread.start()

    def stop(self, message):
        self.running = False
        self.thread.join()
        print(f"\r{message:<60}")

def run_startup_tests():
    project_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    tests_dir = os.path.join(project_dir, "tests")
    if project_dir not in sys.path:
        sys.path.insert(0, project_dir)
    print("\nRunning startup tests...\n")
    try:
        suite = unittest.defaultTestLoader.discover(start_dir=tests_dir, pattern="test.py")
        if suite.countTestCases() == 0:
            print("\033[91mNo tests found. Server will not start.\033[0m")
            raise SystemExit(1)
        runner = unittest.TextTestRunner(verbosity=2)
        result = runner.run(suite)
        if not result.wasSuccessful():
            print("\033[91mStartup tests failed. Server will not start.\033[0m")
            raise SystemExit(1)
        print("\033[92mAll tests passed. Starting...\033[0m\n")
    except SystemExit:
        raise
    except Exception as error:
        print(f"\033[91mTest execution failed: {error}\033[0m")
        raise SystemExit(1)


def initialize_database():
    global engine
    waiter = Waiter("Loading database")
    start = time.perf_counter()
    waiter.start()
    try:
        from core.storage import (indexed_data, age_index, registration_index, friendship_graph)
        engine = QueryEngine(indexed_data, age_index, registration_index, friendship_graph)
    except Exception:
        waiter.stop("Database loading failed.")
        raise
    waiter.stop(f"Database connected successfully in {time.perf_counter() - start:.2f} seconds.")

def parse_id(value):
    return uuid.UUID(value.strip()).int

def format_id(user_id):
    return str(uuid.UUID(int=user_id))

def format_user(user_id, user):
    friends = sorted(engine.get_friends(user_id), key=lambda x: x[0])

    result = [f"# {user['name']}",f"ID: {format_id(user_id)}",
        f"Age: {user['age']}", f"Registration date: {user['registration_date']}",
        f"Friends: {engine.get_friend_count(user_id)}", "", "## Friends"]

    if friends:
        for i, (friend_id, friend) in enumerate(friends, 1):
            result.append(f"{i}. {format_id(friend_id)}")
    else:
        result.append("No friends.")

    return "\n".join(result)

def format_users(users):
    if not users:
        return "No users found."

    result = [f"# Search results: {len(users)}", ""]

    for i, (user_id, user) in enumerate(users, 1):
        result.append(f"{i}. {user['name']} | ID: {format_id(user_id)} | "
            f"Age: {user['age']} | Registration date: {user['registration_date']}")
    return "\n".join(result)

@app.route("/", methods=["GET", "POST"])
def index():
    result = None
    backend_time = None

    if request.method == "POST":
        start = time.perf_counter()
        action = request.form.get("action")

        try:
            if action == "search_id":
                user_id = parse_id(request.form.get("user_id", ""))
                user = engine.search_by_id(user_id)

                if user is None:
                    result = "User not found."
                else:
                    result = format_user(user_id, user)

            elif action == "search_name":
                users = engine.search(request.form.get("query", ""))
                result = format_users(users)

            elif action == "search_age":
                min_age = int(request.form.get("min_age"))
                max_age = int(request.form.get("max_age"))
                users = engine.search_by_age(min_age, max_age)
                result = format_users(users)

            elif action == "search_date":
                start_date = date.fromisoformat(request.form.get("start_date"))
                end_date = date.fromisoformat(request.form.get("end_date"))
                users = engine.search_by_registration_date(str(start_date), str(end_date))
                result = format_users(users)

            elif action == "insert_user":
                name = request.form.get("name", "").strip()
                age = int(request.form.get("age"))
                if not name:
                    raise ValueError("Name cannot be empty.")

                if not 0 <= age <= 120:
                    raise ValueError("Invalid age.")
                user_id = uuid.uuid4().int
                success = engine.insert_user(user_id, {"name": name, "age": age, "friends": []})
                if success:
                    result = format_user(user_id, engine.search_by_id(user_id))
                else:
                    result = "User already exists."

            elif action == "modify_user":
                user_id = parse_id(request.form.get("user_id", ""))
                changes = {}
                name = request.form.get("name", "").strip()
                age = request.form.get("age", "").strip()
                if name:
                    changes["name"] = name
                if age:
                    changes["age"] = int(age)
                    if not 0 <= changes["age"] <= 120:
                        raise ValueError("Invalid age.")
                if not changes:
                    raise ValueError("No changes provided.")
                user = engine.modify_user(user_id, **changes)
                if user is None:
                    result = "User not found."
                else:
                    result = format_user(user_id, user)

            elif action == "delete_user":
                user_id = parse_id(request.form.get("user_id", ""))
                user = engine.delete_user(user_id)
                if user is None:
                    result = "User not found."
                else:
                    result = f"User deleted: {user['name']} ({format_id(user_id)})"

            elif action == "add_friend":
                user_id = parse_id(request.form.get("user_id", ""))
                friend_id = parse_id(request.form.get("friend_id", ""))
                success = engine.add_friend(user_id, friend_id)
                if success:
                    result = format_user(user_id, engine.search_by_id(user_id))
                else:
                    result = "User not found or friendship already exists."

            elif action == "remove_friend":
                user_id = parse_id(request.form.get("user_id", ""))
                friend_id = parse_id(request.form.get("friend_id", ""))
                success = engine.remove_friend(user_id, friend_id)
                if success:
                    result = format_user(user_id, engine.search_by_id(user_id))
                else:
                    result = "User not found or friendship does not exist."
            elif action == "bfs":
                user_id = parse_id(request.form.get("user_id", ""))
                bfs = engine.bfs_traversal(user_id)
                if bfs is None:
                    result = "User not found."
                else:
                    order = bfs["order"]
                    result = [f"# BFS Traversal", f"Reachable users: {len(order)}", "", "## Traversal order"]
                    for i, current_id in enumerate(order[:100], 1):
                        previous = bfs["predecessor"][current_id]
                        previous = format_id(previous) if previous is not None else "None"
                        result.append(f"{i}. {format_id(current_id)} | Distance: {bfs['distance'][current_id]} | Predecessor: {previous} | Color: {bfs['color'][current_id]}")
                    if len(order) > 100:
                        result.append(f"... and {len(order) - 100} more users.")
                    result = "\n".join(result)

            elif action == "shortest_path":
                user_id = parse_id(request.form.get("user_id", ""))
                friend_id = parse_id(request.form.get("friend_id", ""))
                if engine.search_by_id(user_id) is None or engine.search_by_id(friend_id) is None:
                    result = "User not found."
                else:
                    path = engine.shortest_path(user_id, friend_id)
                    if path is None:
                        result = "No path exists between these users."
                    else:
                        result = [f"# Shortest Path", f"Connections: {len(path) - 1}", ""]
                        for i, current_id in enumerate(path, 1):
                            user = engine.search_by_id(current_id)
                            result.append(f"{i}. {user['name']} | ID: {format_id(current_id)}")
                        result = "\n".join(result)

            elif action == "connectivity":
                user_id = parse_id(request.form.get("user_id", ""))
                friend_id = parse_id(request.form.get("friend_id", ""))
                if engine.search_by_id(user_id) is None or engine.search_by_id(friend_id) is None:
                    result = "User not found."
                elif engine.are_connected(user_id, friend_id):
                    result = "These users are connected."
                else:
                    result = "These users are not connected."

            elif action == "components":
                components = engine.connected_components()
                sizes = sorted([len(component) for component in components], reverse=True)
                result = [f"# Connected Components", f"Number of components: {len(components)}", "Total users: " + str(sum(sizes)), "", "## Largest components"]
                for i, size in enumerate(sizes[:20], 1):
                    result.append(f"{i}. {size} users")
                result = "\n".join(result)

            elif action == "statistics":
                field = request.form.get("field")
                stats = engine.get_statistics(field)
                if stats is None:
                    result = "No data available."
                else:
                    result = [f"# Statistics: {field}", f"Minimum: {stats['min']}",
                        f"Maximum: {stats['max']}", f"Average: {stats['average']:.2f}",
                        f"Median: {stats['median']}"]
                    result = "\n".join(result)

            elif action == "top_k":
                k = int(request.form.get("k"))
                field = request.form.get("field")
                if not 1 <= k <= 100:
                    raise ValueError("K must be between 1 and 100.")
                users = engine.top_k_users(k, field)
                if not users:
                    result = "No users found."
                else:
                    result = [f"# Top {len(users)} users by {field}", ""]
                    for i, (user_id, user) in enumerate(users, 1):
                        result.append(f"{i}. {user['name']} | ID: {format_id(user_id)} | Age: {user['age']} | Friends: {user['friend_count']}")
                    result = "\n".join(result)
            else:
                result = "Unknown action."

        except ValueError as error:
            result = f"Error: {error}"
        backend_time = time.perf_counter() - start
    return render_template("index.html", result=result, backend_time=backend_time)

if __name__ == "__main__":
    total_start = time.perf_counter()
    run_startup_tests()
    initialize_database()
    print(f"\nStartup completed in {time.perf_counter() - total_start:.2f} seconds.\n")
    app.run(debug=False)