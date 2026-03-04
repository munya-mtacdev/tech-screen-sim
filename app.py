from flask import Flask, jsonify, request, abort

app = Flask(__name__)

# In-memory data store
tasks = {}
_next_id = 1


def _generate_id():
    global _next_id
    task_id = _next_id
    _next_id += 1
    return task_id


def get_all_tasks():
    return list(tasks.values())


def get_task(task_id):
    return tasks.get(task_id)

def update_complete_task(task_id):
    task = tasks.get(task_id)
    if task is None:
        return None
    # For simplicity, just toggle the completed status
    task["completed"] = not task["completed"]
    return task

def create_task(title, description=""):
    task_id = _generate_id()
    task = {
        "id": task_id,
        "title": title,
        "description": description,
        "completed": False,
    }
    tasks[task_id] = task
    return task


def delete_task(task_id):
    return tasks.pop(task_id, None)


# Routes (only supports CRD operations for tasks)
# Read - List all tasks and Retrieve a specific task
@app.route("/tasks", methods=["GET"])
def list_tasks():
    return jsonify(get_all_tasks()), 200


@app.route("/tasks/<int:task_id>", methods=["GET"])
def retrieve_task(task_id):
    task = get_task(task_id)
    if task is None:
        abort(404, description="Task not found")
    return jsonify(task), 200

# Update - Toggle completion status of a task
@app.route("/tasks/<int:task_id>/complete", methods=["POST"])
def toggle_complete(task_id):
    task = update_complete_task(task_id)
    if task is None:
        abort(404, description="Task not found")
    return jsonify(task), 200

# Create - Add a new task
@app.route("/tasks", methods=["POST"])
def add_task():
    data = request.get_json(silent=True) or {}
    title = data.get("title", "").strip()
    if not title:
        abort(400, description="'title' is required")
    task = create_task(title, data.get("description", ""))
    return jsonify(task), 201

# Delete - Remove a task by ID
@app.route("/tasks/<int:task_id>", methods=["DELETE"])
def remove_task(task_id):
    task = delete_task(task_id)
    if task is None:
        abort(404, description="Task not found")
    return jsonify({"deleted": task_id}), 200

@app.errorhandler(400)
@app.errorhandler(404)
def handle_error(e):
    return jsonify({"error": str(e.description)}), e.code


if __name__ == "__main__":
    app.run(debug=True)
