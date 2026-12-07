from flask import Flask, render_template, request
from datetime import date
import uuid
import time

from core.storage import indexed_data, age_index, registration_index, friendship_graph
from core.query_engine import QueryEngine

app = Flask(__name__)

engine = QueryEngine(indexed_data, age_index, registration_index, friendship_graph)

def parse_id(value):
    return uuid.UUID(value.strip()).int


def format_id(user_id):
    return str(uuid.UUID(int=user_id))


def format_user(user_id, user):
    friends = sorted(engine.get_friends(user_id), key=lambda x: x[0])

    result = [
        f"# {user['name']}",
        f"ID: {format_id(user_id)}",
        f"Age: {user['age']}",
        f"Registration date: {user['registration_date']}",
        f"Friends: {engine.get_friend_count(user_id)}",
        "",
        "## Friends"
    ]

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
        result.append(
            f"{i}. {user['name']} | ID: {format_id(user_id)} | "
            f"Age: {user['age']} | Registration date: {user['registration_date']}"
        )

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
                registration_date = str(date.fromisoformat(request.form.get("registration_date")))
                if not name:
                    raise ValueError("Name cannot be empty.")

                if not 0 <= age <= 120:
                    raise ValueError("Invalid age.")
                user_id = uuid.uuid4().int
                success = engine.insert_user(user_id, {"name": name, "age": age, "registration_date": registration_date, "friends": []})
                if success:
                    result = format_user(user_id, engine.search_by_id(user_id))
                else:
                    result = "User already exists."

            elif action == "modify_user":
                user_id = parse_id(request.form.get("user_id", ""))
                changes = {}
                name = request.form.get("name", "").strip()
                age = request.form.get("age", "").strip()
                registration_date = request.form.get("registration_date", "")

                if name:
                    changes["name"] = name
                if age:
                    changes["age"] = int(age)
                    if not 0 <= changes["age"] <= 120:
                        raise ValueError("Invalid age.")

                if registration_date:
                    changes["registration_date"] = str(date.fromisoformat(registration_date))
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
            else:
                result = "Unknown action."

        except ValueError as error:
            result = f"Error: {error}"
        backend_time = time.perf_counter() - start
    return render_template("index.html", result=result, backend_time=backend_time)


if __name__ == "__main__":
    app.run(debug=False)