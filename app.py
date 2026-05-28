from flask import Flask

app = Flask(__name__)

@app.route("/")
def home():
    return """
    <h1>💧 Water Reminder App</h1>
    <h2>Render Deployment Successful</h2>
    """

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)