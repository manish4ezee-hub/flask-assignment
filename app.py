import json
import os

from flask import Flask, jsonify, redirect, render_template, request, url_for
from pymongo import MongoClient
from pymongo.errors import PyMongoError

app = Flask(__name__)
from pymongo import MongoClient

# Use your Atlas connection string (replace placeholder credentials)
MONGODB_URI = os.getenv("MONGODB_URI", "mongodb+srv://manish:MyPassword123@cluster0.dv660qi.mongodb.net/")
DATA_FILE = os.path.join(os.path.dirname(__file__), "submissions.json")
client = None
db = None
collection = None


def load_local_submissions():
    if not os.path.exists(DATA_FILE):
        return []

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as handle:
            return json.load(handle)
    except (json.JSONDecodeError, OSError):
        return []


def save_submission_locally(name, email):
    submissions = load_local_submissions()
    submissions.append({"name": name, "email": email})

    with open(DATA_FILE, "w", encoding="utf-8") as handle:
        json.dump(submissions, handle, indent=2)

    return True


def get_collection():
    global client, db, collection

    if collection is not None:
        return collection

    try:
        client = MongoClient(MONGODB_URI, serverSelectionTimeoutMS=3000)
        client.admin.command("ping")
        db = client["studentDB"]
        collection = db["students"]
    except (PyMongoError, Exception) as exc:
        app.logger.warning("MongoDB connection unavailable: %s", exc)
        return None

    return collection


@app.route('/')
def home():
    return render_template("index.html")


@app.route('/submit', methods=['POST'])
def submit():
    try:
        name = request.form['name']
        email = request.form['email']

        student_collection = get_collection()
        if student_collection is None:
            return render_template(
                "index.html",
                error="MongoDB connection failed. Check your connection string and network access."
            )

        student_collection.insert_one({
            "name": name,
            "email": email
        })

        return redirect(url_for('success'))

    except Exception as exc:
        return render_template("index.html", error=str(exc))


@app.route('/success')
def success():
    return render_template("success.html")

@app.route('/api', methods=['GET'])
def get_data():
    student_collection = get_collection()
    if student_collection is None:
        data = load_local_submissions()
    else:
        data = list(student_collection.find({}, {"_id": 0}))

    return jsonify(data)
@app.route('/view', methods=['GET'])
def get_data():
    student_collection = get_collection()
    if student_collection is None:
        data = load_local_submissions()
    else:
        data = list(student_collection.find({}, {"_id": 0}))

    return jsonify(data)
if __name__ == '__main__':
    app.run(debug=True)