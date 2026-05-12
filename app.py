from flask import Flask, render_template, request, redirect, url_for
import json
import os
from datetime import datetime, timedelta
app = Flask(__name__)

def load_entries():
    try:
        if os.path.exists('entries.json'):
            with open('entries.json', 'r', encoding='utf-8') as file:
                content = file.read().strip()
                if content:
                    return json.loads(content)
                else:
                    return []
    except (json.JSONDecodeError, FileNotFoundError):
        pass
    return []

def save_entries(entries):
    with open('entries.json', 'w', encoding='utf-8') as file:
        json.dump(entries, file, ensure_ascii=False, indent=2)
entries = load_entries()

@app.route('/')
def index():
    return render_template('index.html', entries=entries)

@app.route('/entry/<int:entry_id>')
def view_entry(entry_id):
    entry = next((entry for entry in entries if entry['id'] == entry_id), None)
    if entry:
        return render_template('detail.html', entry=entry)
    return 'Запись не найдена', 404

@app.route('/add', methods=['GET', 'POST'])
def add_entry():
    if request.method == 'POST':
        title = request.form['title']
        content = request.form['content']
        new_id = max([entry['id'] for entry in entries], default=0) + 1
        new_entry = {
            'id': new_id,
            'title': title,
            'content': content,
            'date': datetime.now().strftime('%Y-%m-%d %H:%M')
        }
        entries.append(new_entry)
        save_entries(entries)
        return redirect(url_for('index'))
    return render_template('add.html')

@app.route('/edit/<int:entry_id>', methods=['GET', 'POST'])
def edit_entry(entry_id):
    entry = next((entry for entry in entries if entry['id'] == entry_id), None)
    if not entry:
        return 'Запись не найдена', 404
    if request.method == 'POST':
        entry['title'] = request.form['title']
        entry['content'] = request.form['content']
        save_entries(entries)
        return redirect(url_for('index'))
    return render_template('edit.html', entry=entry)

@app.route('/delete/<int:entry_id>', methods=['POST'])
def delete_entry(entry_id):
    global entries
    entries = [entry for entry in entries if entry['id'] != entry_id]
    save_entries(entries)
    return redirect(url_for('index'))

@app.route('/search')
def search():
    query = request.args.get('q', '').lower()
    if query:
        filtered_entries = [entry for entry in entries if query in entry['title'].lower()]
        return render_template('index.html', entries=filtered_entries)
    return redirect(url_for('index'))

@app.route('/filter/week')
def filter_week():
    week_ago = datetime.now() - timedelta(days=7)
    filtered_entries = []
    for entry in entries:
        entry_date = datetime.strptime(entry['date'], '%Y-%m-%d %H:%M')
        if entry_date >= week_ago:
            filtered_entries.append(entry)
    return render_template('index.html', entries=filtered_entries)

if __name__ == '__main__':
    app.run(debug=True)