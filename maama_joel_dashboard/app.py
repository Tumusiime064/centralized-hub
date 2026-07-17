from flask import Flask, render_template, request, redirect
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)
# This creates a local database file in your project folder
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///maama_joel.db'
db = SQLAlchemy(app)

# Database Models
class Gadget(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    price = db.Column(db.String(50))

class Message(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    sender = db.Column(db.String(50))
    content = db.Column(db.Text)

# Routes
@app.route('/')
def index():
    gadgets = Gadget.query.all()
    return render_template('index.html', gadgets=gadgets)

@app.route('/add_gadget', methods=['POST'])
def add_gadget():
    new_gadget = Gadget(name=request.form['name'], price=request.form['price'])
    db.session.add(new_gadget)
    db.session.commit()
    return redirect('/')

@app.route('/contact', methods=['POST'])
def contact():
    new_msg = Message(sender=request.form['name'], content=request.form['msg'])
    db.session.add(new_msg)
    db.session.commit()
    return "Message sent to Maama Joel Electronics!"

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
