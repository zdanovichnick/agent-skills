from flask import Flask
from orders import place

app = Flask(__name__)


@app.post("/orders")
def create():
    return place()
