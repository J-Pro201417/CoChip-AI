from flask import Flask

app = Flask(__name__)

@app.route("/")
def home():
    return """
    <html>
    <head>
        <title>CoChip AI</title>
    </head>
    <body style="background:black;color:#00ff88;font-family:Arial;text-align:center;padding-top:50px;">
        <h1>COCHIP AI</h1>
        <p>Created by J-Pro</p>
        <p>CoChip AI is currently under development.</p>
    </body>
    </html>
    """

if __name__ == "__main__":
    app.run()