from flask import Flask, render_template
from models import db

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///diroba_hub.db'
db.init_app(app)

@app.route('/')
def home():
    return "<h1>Diroba City</h1><p>Founder: Tumusiime Moses</p><p>Welcome to the Ultimate Centralized School Hub.</p>"

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
