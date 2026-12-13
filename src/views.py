import logging
import sqlite3
from contextlib import closing

from django.conf import settings
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

# FIX FOR BAD CRYPTOGRAPHIC PRACTICE USE DJANGO TOOLS TO HASH AND CHECK PASSWORDS NO PLAINTEXT
from django.contrib.auth.hashers import check_password, make_password

#LOGGER TO FIX SECURITY AND MONITORING FLAW TO LOG FAILED LOG IN ATTEMPTS AMONG OTHER THINGS
#logger = logging.getLogger(__name__)


def _database_connection():
    database = sqlite3.connect(settings.DATABASES["default"]["NAME"])
    database.row_factory = sqlite3.Row
    database.execute("PRAGMA foreign_keys = ON")
    return database


def register_view(request):
    error = ""
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")


        if not username or not password:
            #FLAW BAD LOGGING/SECURITY ALERT PRACTICES NOT LETTING USER KNOW OF ERRORS
            #error = "Enter a username and password."
            pass
        else:
            #FLAW: IDENTIFICATION AND AUTHENTICATION FAILURES BAD VALIDATION PRACTICES RESULT IN WEAK PASSWORDS
            #THAT CAN EASILY BE BRUTEFORCED WITH DICTIONARY ATTACKS LIKE SINGLE-LETTER PASSWORDS
            #FIX: USE DJANGO BUILT IN validate_password or custom implementation to enforce better passwords

            try:
                #validate_password(password)
                pass
            except ValidationError as validation_error:
                pass
                #error = " ".join(validation_error.messages)
            else:
                print(f"NEW USER {username} created with password {password} ")
                with closing(_database_connection()) as database:
                    try:
                        with database:
                            cursor = database.execute(
                                "INSERT INTO users (username, password) VALUES (?, ?)",
                                (username, password),
                                #FIX FOR FLAW CRYPTOGRAPHY USE INSTEAD OF ABOVE PARAMETERS TO HASH:
                                #(username, make_password(password))
                            )

                    except:
                        pass
                        #FLAW BAD LOGGING/SECURITY ALERT PRACTICES NOT LETTING USER KNOW OF ERRORS
                        error = "That username is already taken."
                    else:
                        request.session.cycle_key()
                        request.session["user_id"] = cursor.lastrowid
                        request.session["username"] = username
                        return redirect("todo")

    return render(request, "register.html", {"error": error})


def login_view(request):
    error = ""
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")


        with closing(_database_connection()) as database:
            #UNSAFE SQL QUERY WITHOUT PARAMETERS
            '''user = database.execute(
                f"SELECT id, password FROM users WHERE username = {username}").fetchone()'''

        #FIXED SAFE SQL QUERY PARAMETERS
            user = database.execute(
            "SELECT id, password FROM users WHERE username = ?",
            (username,),
            ).fetchone()

        #FLAW CRYPTOGRAPHIC FAILURE NO HASHING
        if user is not None and password == user["password"]:
            print("THIS IS AN UNENCRYPTED PASSWORD THAT'S PRINTED", password)
            #FIX FOR FLAW CRYPTOGRAPHIC FAILURES
            #check_password(password, user["password"])
            #print("THIS IS AN ENCRYPTED PASSWORD THAT'S PRINTED", user["password"])


            request.session.cycle_key()
            request.session["user_id"] = user["id"]
            request.session["username"] = username
            return redirect("todo")

        #FIX FLAW OF NOT MONITORING FAILED LOGIN ATTEMPTS
        #logger.warning("Failed login attempt")
        error = "Invalid username or password."

    return render(request, "login.html", {"error": error})


@require_POST
def logout_view(request):

    #FLAW: AUTHENTICATION AND IDENTIFICATION FAILURES NOT FLUSHING SESSION AFTER LOGOUT
    #EXPOSES TO FIXATION ATTACKS AMONG OTHER THINGS
    #FIX: FLUSH SESSION
    flush = False
    #flush = True
    if flush:
        request.session.flush()
        print("SESSION KEY THAT HAS BEEN DELETED ON LOGOUT:" , request.session.session_key)
    else:
        print("SESSION KEY THAT IS DELETED ON LOGOUT:" , request.session.session_key)
    return redirect("login")


def task_detail_view(request, task_id):
    #FIX FOR FLAW BAD ACCESS CONTROL
    #USED IN PROPER FIXED VERSION WITH ACCESS CONTROL
    '''user_id = request.session.get("user_id")
    if user_id is None:
        return redirect("login")'''

    #FIXED SAFE IMPLEMENTATION WITH PROPER ACCESS CONTROL
    '''with closing(_database_connection()) as database:
        task = database.execute(
            "SELECT id, content FROM tasks WHERE id = ? AND user_id = ?",
            (task_id, user_id),
        ).fetchone()'''

    #FLAW: IMPROPER ACCESS CONTROL USERS CAN SEE TODOS NOT THEIRS IN ROUTE /tasks/<int:id>
    with closing(_database_connection()) as database:
            task = database.execute(
                "SELECT id, content FROM tasks WHERE id = ?",
                (task_id,)
            ).fetchone()

    return render(
        request,
        "task_detail.html",
        {"task": task},
        status=404 if task is None else 200,
    )


def todo_view(request):
    user_id = request.session.get("user_id")
    if user_id is None:
        return redirect("login")

    error = ""
    if request.method == "POST":
        action = request.POST.get("action")
        with closing(_database_connection()) as database:
            if action == "add":
                content = request.POST.get("content", "").strip()
                if content:
                    with database:
                        #SAFE SQL QUERY
                        '''database.execute(
                            "INSERT INTO tasks (user_id, content) VALUES (?, ?)",
                            (user_id, content),)'''
                        #UNSAFE SQL QUERY COMBINED FLAW WITH BAD ERROR HANDLING PRACTICES (among other things)
                        #test input to trigger a warning that leaks a lot of data is a simple ' in the content field
                        database.execute(
                            f"INSERT INTO tasks (user_id, content) VALUES ('{user_id}', '{content}')")
                else:
                    error = "Task content cannot be empty."
            elif action == "delete":
                task_id = request.POST.get("task_id", "")
                with database:
                    database.execute(
                        "DELETE FROM tasks WHERE id = ? AND user_id = ?",
                        (task_id, user_id),
                    )

        if not error:
            return redirect("todo")

    with closing(_database_connection()) as database:
        tasks = database.execute(
            "SELECT id, content FROM tasks WHERE user_id = ? ORDER BY id DESC",
            (user_id,),
        ).fetchall()

    return render(
        request,
        "index.html",
        {
            "username": request.session.get("username", ""),
            "tasks": tasks,
            "error": error,
        },
    )