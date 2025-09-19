from flask import Flask, render_template, url_for, session, request, redirect
from DBscripts import *

app = Flask(__name__)
app.config["SECRET_KEY"] = "0000000"

dbmanager = DBmanager("database.db")

def is_authorized():
    return session.get("account_login", None) is not None

@app.route("/")
def index():
    return render_template("index.html", is_authorized=is_authorized())

@app.route("/main")
def main():
    return render_template("main.html", is_authorized=is_authorized())

@app.route("/registration", methods=["GET", "POST"])
def registration():

    if is_authorized():
        return redirect(url_for("index", is_authorized=is_authorized()))

    if request.method == "POST":
        login = request.form["input_login"]
        password = request.form["input_password"]
        name = request.form["input_name"]
        description = request.form["input_description"]
        type = request.form["input_type"]
        if not dbmanager.check_is_user_exists(login):
            dbmanager.add_user(login, password, name, description, type)
            session["account_login"] = login
            session['username'] = name
            session['user_description'] = description

            return render_template("index.html", is_authorized=is_authorized())

    return render_template("registration.html")

@app.route("/entrance", methods=["GET", "POST"])
def entrance():
    if is_authorized():
        return redirect(url_for("index", is_authorized=is_authorized()))

    if request.method == "POST":
        login = request.form["input_login_entrance"]
        password = request.form["input_password_entrance"]
        if dbmanager.check_is_right_userdata(login, password):
            session["account_login"] = login

            return render_template("index.html", is_authorized=is_authorized())

    return render_template("entrance.html")

@app.route("/logout")
def logout():
    if not is_authorized():
        return redirect(url_for("index"))

    session.clear()
    return redirect(url_for("index"))

@app.route("/projects")
def projects():

    all_project = dbmanager.get_projects()

    return render_template("projects.html", projects=all_project, is_authorized=is_authorized())

@app.route("/createprojects", methods=["GET", "POST"])
def createprojects():
    if request.method == "POST" and is_authorized():
        author = session['username']
        title = request.form["input_title_project"]
        description = request.form["input_description_project"]
        budget = request.form["input_budget_project"]

        dbmanager.add_projects(author, title, description, budget)

        return redirect(url_for("projects", is_authorized=is_authorized()))

    return render_template("createprojects.html")

@app.route("/freelancers")
def freelancers():

    all_freelancers = dbmanager.get_freelancers()

    return render_template("freelancers.html", freelancers=all_freelancers, is_authorized=is_authorized(), count=len(all_freelancers))

@app.route("/applications/<int:project_id>", methods=["POST"])
def applications(project_id):
    if request.method == "POST" and is_authorized():
        sender_login = session['account_login']

        sender_id = dbmanager.execute(
            """
            SELECT логін FROM Користувачі WHERE логін = ?
            """, [sender_login], fetch_count=1)[0]

        sender_description = dbmanager.execute(
            """
            SELECT опис FROM Користувачі WHERE логін = ?
            """, [sender_login], fetch_count=1)[0]

        dbmanager.add_applications(sender_id, project_id, sender_description)

        return redirect(url_for("projects", is_authorized=is_authorized()))
    return redirect(url_for("index"))

@app.route("/project/<int:project_id>/applications", methods=["GET"])
def project_applications(project_id):
    project = dbmanager.execute(
        "SELECT * FROM Проєкти WHERE номер = ?", [project_id], fetch_count=1
    )

    if not project:
        return "Проєкт не знайдено", 404

    applications = dbmanager.execute(
        """
        SELECT Заявки.номер, Користувачі.імя, Заявки.текст, Заявки.створений
        FROM Заявки
        JOIN Користувачі ON Заявки.відправник = Користувачі.логін
        WHERE Заявки.отримувач = ?
        """, [project_id]
    )

    return render_template("project_applications.html", project=project, applications=applications, is_authorized=is_authorized())


app.run(debug=True)