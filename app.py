from threading import Lock

from flask import Flask, abort, redirect, render_template, request, url_for

app = Flask(__name__)

tasks = []
next_id = 1
tasks_lock = Lock()


def find_task(task_id):
    for task in tasks:
        if task["id"] == task_id:
            return task
    abort(404)


@app.get("/")
def index():
    query = request.args.get("q", "").strip()
    with tasks_lock:
        found_tasks = [
            task.copy() for task in tasks if query.casefold() in task["title"].casefold()
        ]
    return render_template("index.html", tasks=found_tasks, query=query)


@app.route("/add", methods=["GET", "POST"])
def add_task():
    global next_id

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        if not title:
            return render_template("add.html", error="Введите название задачи."), 400

        with tasks_lock:
            tasks.append({"id": next_id, "title": title, "done": False})
            next_id += 1
        return redirect(url_for("index"))

    return render_template("add.html")


@app.route("/edit/<int:task_id>", methods=["GET", "POST"])
def edit_task(task_id):
    if request.method == "GET":
        with tasks_lock:
            task = find_task(task_id).copy()
        return render_template("edit.html", task=task)

    title = request.form.get("title", "").strip()
    done = "done" in request.form
    with tasks_lock:
        task = find_task(task_id)
        if title:
            task.update(title=title, done=done)
            return redirect(url_for("index"))

    form_task = {"title": title, "done": done}
    return render_template(
        "edit.html", task=form_task, error="Введите название задачи."
    ), 400


@app.post("/delete/<int:task_id>")
def delete_task(task_id):
    with tasks_lock:
        tasks.remove(find_task(task_id))
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(port=5056)
