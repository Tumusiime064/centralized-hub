import csv, os
from datetime import datetime, timedelta
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)
LICENSE_FILE = 'license.txt'

def get_profit_totals():
    totals = {'week': 0, 'month': 0, 'year': 0}
    if not os.path.exists('inventory.csv'): return totals
    now = datetime.now()
    with open('inventory.csv', 'r') as f:
        for row in csv.reader(f):
            if len(row) < 5: continue
            profit = float(row[3])
            date = datetime.fromisoformat(row[4])
            if now - date <= timedelta(days=7): totals['week'] += profit
            if now - date <= timedelta(days=30): totals['month'] += profit
            if now - date <= timedelta(days=365): totals['year'] += profit
    return totals

def get_license_info():
    if not os.path.exists(LICENSE_FILE) or os.path.getsize(LICENSE_FILE) == 0:
        with open(LICENSE_FILE, 'w') as f: f.write(datetime.now().isoformat())
    with open(LICENSE_FILE, 'r') as f:
        start_date = datetime.fromisoformat(f.read().strip())
    days_left = 3 - (datetime.now() - start_date).days
    return {'status': 'TRIAL' if days_left > 0 else 'EXPIRED', 'days_left': max(0, days_left)}

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST' and 'name' in request.form:
        profit = float(request.form['sell']) - float(request.form['cost'])
        with open('inventory.csv', 'a', newline='') as f:
            csv.writer(f).writerow([request.form['name'], request.form['cost'], request.form['sell'], profit, datetime.now().isoformat()])
        return redirect(url_for('index'))
    return render_template('index.html', lic=get_license_info(), totals=get_profit_totals())

if __name__ == '__main__': app.run(debug=True)

