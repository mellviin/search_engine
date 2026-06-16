from flask import Flask, render_template, request, redirect
from search_engine import search
import os
import subprocess

app = Flask(__name__)

@app.route("/", methods=["GET", "POST"])
def home():

    data = None
    if request.method == "POST":
        query = request.form["query"]
        data=search(query,"all")
    return render_template( 
        "index.html",
        data=data
    )

@app.route("/open")
def open_file():

    file_path = request.args.get("path")

    print("OPEN FILE:", repr(file_path))

    if file_path and os.path.exists(file_path):

        print("FILE EXISTS")

        os.startfile(file_path)

    else:
        print("FILE NOT FOUND")

    return "", 204

@app.route("/open_location")
def open_location():

    file_path = request.args.get("path")

    print("LOCATION REQUEST:", repr(file_path))

    if file_path and os.path.exists(file_path):

        subprocess.Popen(
            f'explorer /select,"{file_path}"'
        )

    return "", 204

if __name__=="__main__":
    app.run(debug=True)
    
        