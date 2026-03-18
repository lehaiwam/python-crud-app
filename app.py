# Imports
from flask import Flask, render_template, redirect, request
from flask_scss import Scss
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

LOCAL_HOST = "127.0.0.1"
PORT = 5000

# The application
app = Flask(__name__)
Scss(app)

# Connection to database...
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///sql_database.db"
app.config["SQLACHEMY_TRACK_MODIFICATION"] = False
db = SQLAlchemy(app)


# Data class - Row of data
class MyTask(db.Model):
    id = db.Column( db.Integer, primary_key=True )
    content = db.Column( db.String(100), nullable=False )
    created = db.Column( db.DateTime, default=datetime.now())
    status = db.Column( db.Boolean, default=False )

    def __repr__(self):
        return(f"Task {self.id}")


with app.app_context():
    db.create_all()


# Routes to different webpages
@app.route("/", methods=["POST", "GET"])
@app.route("/index", methods=["POST", "GET"])
def index():
    # Add a task
    if request.method == "POST":
        current_task = request.form['content']
        new_task = MyTask(content=current_task) #Note all the other fields have default values

        try:
            db.session.add(new_task)
            db.session.commit()
            return redirect("/")
        except Exception as err :
            print(f"ERROR: {err}")
            return( f"ERROR: {err}")
    else: # Get all current tasks
        tasks = MyTask.query.order_by(MyTask.created).all()
        return render_template(
            "index.html",
            tasks=tasks,
        )


# Delete a task
@app.route("/delete/<int:id>")
def delete(id:int):
    delete_task = MyTask.query.get_or_404(id)
    try:
        db.session.delete(delete_task)
        db.session.commit()
        return redirect("/")
    
    except Exception as err :
        print(f"Delete task ERROR: {err}")
        return( f"ERROR: {err}")


# Edit a task
@app.route("/edit/<int:id>", methods=["POST", "GET"])
def edit(id:int):
    edit_task = MyTask.query.get_or_404(id)
    if request.method == "POST":
        edit_task.content = request.form['content']

        if request.form['status'] == "False":
            new_status = False
        else:
            new_status = True
            
        if new_status != edit_task.status:
            edit_task.status = new_status
        
        try:
            db.session.commit()
            return redirect("/")
        except Exception as err :
            print(f"Edit task ERROR: {err}")
            return( f"ERROR: {err}")
    else:
        # Return a template wherein we can change the task
        print(f"Edit Task: {edit_task}")
        return render_template(
            "edit_task.html",
            task = edit_task,
        )


# Runner and Debugger
if __name__ == "__main__":
    app.run(host=LOCAL_HOST, port=PORT, debug=True)