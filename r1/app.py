import sqlite3
import random
from collections import Counter
from flask import Flask, render_template, request, g, session, flash, redirect, url_for

app = Flask(__name__)
app.secret_key = 'dev_key_for_friends_and_family_game'
DATABASE = 'names.db'

def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

def init_db():
    with app.app_context():
        db = get_db()
        with app.open_resource('schema.sql', mode='r') as f:
            db.cursor().executescript(f.read())
        
        names = ['Ryan', 'Jess', 'Izzy', 'Sam', 'Mary', 'Ian', 'Kate', 'Eleanor', 'Matthew', 'Derek', 'Cath', 'Nicola']
        for name in names:
            db.execute('INSERT INTO names (name) VALUES (?)', (name,))
        db.commit()

# Ensure DB is initialized when app starts
with app.app_context():
    try:
        init_db()
    except Exception as e:
        print(f"Error initializing DB: {e}")

@app.route('/', methods=['GET', 'POST'])
def index():
    db = get_db()
    
    # Ensure we have a target
    if 'target_name' not in session:
        cur = db.execute('SELECT name FROM names')
        rows = cur.fetchall()
        if not rows:
            # If DB is empty (all guessed), maybe reset?
            # Or just show game over.
            # But the logic below handles resetting if empty after correct guess.
            # If it's empty on load, it means previous session finished? 
            # Or DB persisted emptiness?
            # We re-init DB on app launch, so it should be full.
            # If session has no target, pick one.
            # If rows empty here, it means we ran out of names.
             return "All names guessed! Restart app to play again."
        
        target_name = random.choice(rows)['name']
        session['target_name'] = target_name
    
    if request.method == 'POST':
        guess = request.form['name'].strip()
        target = session.get('target_name')
        
        if not guess:
             flash("Please enter a name.", 'warning')
             return render_template('index.html')

        if not target:
            # Should not happen if logic above works
             return redirect(url_for('index'))

        # Logic comparison
        if guess.lower() == target.lower():
            # Correct
            flash(f"Correct! The answer was {target}. A new name has been selected.", 'success')
            
            # Remove from DB
            db.execute('DELETE FROM names WHERE name = ?', (target,))
            db.commit()
            
            # Select new target
            cur = db.execute('SELECT name FROM names')
            rows = cur.fetchall()
            if not rows:
                session.pop('target_name', None)
                flash("You have guessed all the names! Game Reset.", 'info')
                init_db()
                return redirect(url_for('index'))
            
            new_target = random.choice(rows)['name']
            session['target_name'] = new_target
            
        else:
            # Incorrect - Calculate stats
            target_l = target.lower()
            guess_l = guess.lower()
            
            # Correct length?
            correct_len = (len(guess_l) == len(target_l))
            
            # Correct position
            correct_place_count = 0
            min_len = min(len(guess_l), len(target_l))
            for i in range(min_len):
                if guess_l[i] == target_l[i]:
                    correct_place_count += 1
            
            # Correct letter wrong place
            target_counts = Counter(target_l)
            guess_counts = Counter(guess_l)
            
            total_common = 0
            for char in guess_counts:
                if char in target_counts:
                    total_common += min(guess_counts[char], target_counts[char])
            
            correct_wrong_place_count = total_common - correct_place_count
            
            # Construct message
            # len_msg = "the correct length" if correct_len else "not the correct length"
            
            # msg = (f"Your guess was wrong, it was {len_msg}, "
            #        f"{correct_wrong_place_count} letters were correct and in the wrong place, "
            #        f"and {correct_place_count} letters were correct and in the correct place.")
            # flash(msg, 'danger')

            feedback = {
                'correct_len': correct_len,
                'correct_wrong_place_count': correct_wrong_place_count,
                'correct_place_count': correct_place_count
            }
            return render_template('index.html', feedback=feedback)
            
    return render_template('index.html')


if __name__ == '__main__':
    app.run()
