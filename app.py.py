import os
from flask import Flask, render_template

# Force the directory to the folder where this script is saved
current_dir = os.path.dirname(os.path.abspath(__file__))
os.chdir(current_dir)

app = Flask(__name__, template_folder=os.path.join(current_dir, 'templates'))

@app.route('/')
def index():
    return render_template('index.html')

if __name__ == '__main__':
    # Using Port 8080 to avoid Windows interference
    app.run(debug=True, host='127.0.0.1', port=8080)