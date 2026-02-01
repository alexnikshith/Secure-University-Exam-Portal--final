from flask import Flask, render_template, session, redirect, request, abort
from auth import auth
from access_control import has_access
import sqlite3
from crypto_utils import decode_and_decrypt

app = Flask(__name__)
app.secret_key = "examportal_secret"

# ---------------- REGISTER BLUEPRINT ----------------
app.register_blueprint(auth)

# ---------------- HOME ----------------
@app.route('/')
def home():
    return redirect('/login')

# ---------------- DASHBOARD ----------------
@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect('/login')
    return render_template('dashboard.html')

# ---------------- PROFILE ----------------
@app.route('/profile')
def profile():
    if 'user_id' not in session:
        return redirect('/login')

    return render_template(
        "profile.html",
        username=session.get('username'),
        email=session.get('email'),
        role=session.get('role')
    )

# ---------------- EXAMS LIST ----------------
@app.route('/exams')
def exams():
    role = session.get('role')
    if not has_access(role, "view_exams"):
        abort(403)

    # Fetch dynamic exams from database
    conn = sqlite3.connect("database.db")
    cur = conn.cursor()
    cur.execute("SELECT id, name FROM exams WHERE is_active = 1 ORDER BY created_at DESC")
    db_exams = cur.fetchall()
    conn.close()

    # Convert to list of dicts
    exam_list = [{"id": row[0], "name": row[1]} for row in db_exams]
    
    # Add hardcoded exams for backward compatibility (optional)
    exam_list.extend([
        {"id": 9001, "name": "Cyber Security Basics (Demo)"},
        {"id": 9002, "name": "Network Security (Demo)"}
    ])
    
    return render_template("exams.html", exams=exam_list)

# ---------------- TAKE EXAM ----------------
@app.route('/exam/<int:exam_id>', methods=['GET', 'POST'])
def take_exam(exam_id):
    # Check if user is logged in
    if 'user_id' not in session:
        return redirect('/login')
    
    import sqlite3
    from crypto_utils import encrypt_and_encode, encode_data, decode_and_decrypt

    # Check if this is a demo exam (ID >= 9000) or database exam
    if exam_id >= 9000:
        # Demo exams (hardcoded)
        questions = [
            {
                "q": "What does OTP stand for?",
                "options": ["One Time Password", "Online Test Protocol", "Open Transfer Policy"],
                "answer": "One Time Password"
            },
            {
                "q": "Which is used for password storage?",
                "options": ["Plain text", "Hashing", "Encoding"],
                "answer": "Hashing"
            }
        ]
    else:
        # Fetch questions from database
        conn = sqlite3.connect("database.db")
        cur = conn.cursor()
        cur.execute("""
            SELECT question_text, option_1, option_2, option_3, option_4, correct_answer_encrypted, question_order
            FROM exam_questions
            WHERE exam_id = ?
            ORDER BY question_order
        """, (exam_id,))
        db_questions = cur.fetchall()
        conn.close()

        if not db_questions:
            return "Exam not found or has no questions", 404

        # Convert database rows to question format
        questions = []
        for row in db_questions:
            q_text, opt1, opt2, opt3, opt4, correct_enc, _ = row
            options = [opt1, opt2, opt3]
            if opt4:  # Include 4th option if it exists
                options.append(opt4)
            
            # Decrypt the correct answer for server-side comparison
            correct_answer = decode_and_decrypt(correct_enc)
            
            questions.append({
                "q": q_text,
                "options": options,
                "answer": correct_answer
            })

    if request.method == 'POST':
        # DEBUG: WHAT FLASK RECEIVES
        form_data = request.form.to_dict()
        print("\n" + "="*50)
        print("FORM DATA RECEIVED:", form_data)
        print("USER_ID in session:", session.get('user_id'))
        print("="*50 + "\n")

        score = 0
        total = len(questions)

        for index, q in enumerate(questions, start=1):
            key = f"q{index}"
            user_ans = form_data.get(key)

            if user_ans is None:
                print(f"[WARNING] {key} NOT FOUND in form data")
                continue

            # normalize input
            user_ans_clean = user_ans.strip().lower()
            correct_ans_clean = q["answer"].strip().lower()

            # encoding demo (does NOT affect evaluation)
            encoded_answer = encode_data(user_ans)
            print(f"{key} encoded:", encoded_answer)
            print(f"{key} user answer: '{user_ans_clean}'")
            print(f"{key} correct answer: '{correct_ans_clean}'")
            
            if user_ans_clean == correct_ans_clean:
                score += 1
                print(f"[CORRECT] {key} CORRECT!")
            else:
                print(f"[WRONG] {key} WRONG")

        percentage = (score / total) * 100
        print("\n" + "="*50)
        print(f"FINAL SCORE: {score} / {total} = {percentage}%")
        print("="*50 + "\n")

        try:
            # Encrypt marks before DB storage
            enc_score = encrypt_and_encode(str(score))
            enc_total = encrypt_and_encode(str(total))
            enc_percentage = encrypt_and_encode(str(percentage))
            
            print("Encrypted score:", enc_score[:30] + "...")
            print("Connecting to database...")

            conn = sqlite3.connect("database.db", timeout=10)
            cur = conn.cursor()

            print(f"Inserting result for user_id: {session['user_id']}")
            cur.execute("""
                INSERT INTO results (user_id, score, total, percentage)
                VALUES (?, ?, ?, ?)
            """, (session['user_id'], enc_score, enc_total, enc_percentage))

            conn.commit()
            print("[SUCCESS] Database commit successful!")
            
            # Verify the insert
            cur.execute("SELECT COUNT(*) FROM results WHERE user_id=?", (session['user_id'],))
            count = cur.fetchone()[0]
            print(f"Total results for this user: {count}")
            
            conn.close()
        except Exception as e:
            print(f"[ERROR] DATABASE ERROR: {e}")
            import traceback
            traceback.print_exc()

        return redirect('/results')

    return render_template("take_exam.html", questions=questions)
# ---------------- STUDENT RESULTS ----------------
@app.route('/results')
def results():
    if 'user_id' not in session:
        return redirect('/login')

    import sqlite3
    from crypto_utils import decode_and_decrypt

    print("\n" + "="*50)
    print("RESULTS PAGE - User ID:", session.get('user_id'))
    print("="*50)

    conn = sqlite3.connect("database.db", timeout=10)
    cur = conn.cursor()

    cur.execute("""
        SELECT score, total, percentage
        FROM results
        WHERE user_id = ?
        ORDER BY id DESC
        LIMIT 1
    """, (session['user_id'],))

    row = cur.fetchone()
    
    print("Database row fetched:", row)
    conn.close()

    if not row:
        print("[WARNING] NO RESULTS FOUND for this user!")
        return render_template("results.html",
                               score=0,
                               total=0,
                               percentage=0)

    try:
        # 🔓 DECRYPT CORRECTLY
        print("Attempting to decrypt results...")
        score = int(decode_and_decrypt(row[0]))
        total = int(decode_and_decrypt(row[1]))
        percentage = round(float(decode_and_decrypt(row[2])), 2)
        
        print(f"[SUCCESS] Decrypted: {score}/{total} = {percentage}%")
        print("="*50 + "\n")
    except Exception as e:
        print(f"[ERROR] DECRYPTION ERROR: {e}")
        import traceback
        traceback.print_exc()
        return render_template("results.html",
                               score=0,
                               total=0,
                               percentage=0)

    return render_template(
        "results.html",
        score=score,
        total=total,
        percentage=percentage
    )



# ---------------- TEACHER DASHBOARD ----------------
@app.route('/teacher_dashboard')
def teacher_dashboard():
    if 'user_id' not in session or session.get('role') not in ['Teacher', 'Faculty']:
        return redirect('/login')

    import sqlite3
    from crypto_utils import decode_and_decrypt

    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    cur.execute("""
        SELECT users.username, users.email,
               results.score, results.total, results.percentage
        FROM results
        JOIN users ON users.id = results.user_id
        ORDER BY results.id DESC
    """)

    raw_records = cur.fetchall()
    
    # Fetch exams created by this teacher
    cur.execute("""
        SELECT id, name, created_at FROM exams 
        WHERE created_by = ? 
        ORDER BY created_at DESC
    """, (session['user_id'],))
    db_exams = cur.fetchall()
    exams = [{"id": r[0], "name": r[1], "date": r[2]} for r in db_exams]

    conn.close()

    records = []
    for r in raw_records:
        def safe_decode(val):
            if isinstance(val, str):  # encrypted
                return decode_and_decrypt(val)
            return val                # old numeric rows

        records.append({
            "username": r[0],
            "email": r[1],
            "score": int(safe_decode(r[2])),
            "total": int(safe_decode(r[3])),
            "percentage": round(float(safe_decode(r[4])), 2)
        })

    return render_template("teacher_dashboard.html", records=records, exams=exams)


# ---------------- CREATE EXAM (FACULTY ONLY) ----------------
@app.route('/create_exam', methods=['GET', 'POST'])
def create_exam():
    # Check if user is logged in
    if 'user_id' not in session:
        return redirect('/login')
    
    # Authorization: Only Faculty/Teacher can create exams
    role = session.get('role')
    if not has_access(role, 'create_exam'):
        abort(403)
    
    if request.method == 'POST':
        from crypto_utils import encrypt_and_encode
        import json
        
        # Get exam name
        exam_name = request.form.get('exam_name')
        
        # Get questions data (sent as JSON string)
        questions_json = request.form.get('questions_data')
        questions_data = json.loads(questions_json)
        
        print(f"Creating exam: {exam_name}")
        print(f"Number of questions: {len(questions_data)}")
        
        # Insert exam into database
        conn = sqlite3.connect("database.db")
        cur = conn.cursor()
        
        # Create exam
        cur.execute("""
            INSERT INTO exams (name, created_by, is_active)
            VALUES (?, ?, 1)
        """, (exam_name, session['user_id']))
        
        exam_id = cur.lastrowid
        print(f"Exam created with ID: {exam_id}")
        
        # Insert questions
        for idx, q in enumerate(questions_data, start=1):
            question_text = q['question']
            options = q['options']  # List of options
            correct_answer = q['correct']
            
            # Encrypt the correct answer
            correct_answer_enc = encrypt_and_encode(correct_answer)
            
            # Insert question (support 3-4 options)
            cur.execute("""
                INSERT INTO exam_questions 
                (exam_id, question_text, option_1, option_2, option_3, option_4, correct_answer_encrypted, question_order)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                exam_id,
                question_text,
                options[0] if len(options) > 0 else None,
                options[1] if len(options) > 1 else None,
                options[2] if len(options) > 2 else None,
                options[3] if len(options) > 3 else None,
                correct_answer_enc,
                idx
            ))
        
        conn.commit()
        conn.close()
        
        print(f"[SUCCESS] Exam '{exam_name}' created with {len(questions_data)} questions!")
        return redirect('/teacher_dashboard')
    
    return render_template('create_exam.html')


# ---------------- ADMIN DASHBOARD ----------------
@app.route('/admin_dashboard')
def admin_dashboard():
    # Check if user is logged in and has Admin role
    if 'user_id' not in session or session.get('role') != 'Admin':
        abort(403)  # Forbidden
    
    # Check permission
    if not has_access(session.get('role'), 'view_users'):
        abort(403)
    
    import sqlite3
    from crypto_utils import decode_and_decrypt
    
    conn = sqlite3.connect("database.db")
    cur = conn.cursor()
    
    # Get all users
    cur.execute("""
        SELECT id, username, email, role
        FROM users
        ORDER BY role, username
    """)
    all_users = cur.fetchall()
    
    # Get all results with user info
    cur.execute("""
        SELECT results.id, users.username, users.email,
               results.score, results.total, results.percentage, results.user_id
        FROM results
        JOIN users ON users.id = results.user_id
        ORDER BY results.id DESC
    """)
    raw_results = cur.fetchall()
    conn.close()
    
    # Separate students and faculty
    students = [u for u in all_users if u[3] == 'Student']
    faculty = [u for u in all_users if u[3] in ['Teacher', 'Faculty']]
    
    # Decrypt results
    results_list = []
    for r in raw_results:
        def safe_decode(val):
            if isinstance(val, str):  # encrypted
                try:
                    return decode_and_decrypt(val)
                except:
                    return val
            return val
        
        results_list.append({
            "result_id": r[0],
            "username": r[1],
            "email": r[2],
            "score": int(safe_decode(r[3])),
            "total": int(safe_decode(r[4])),
            "percentage": round(float(safe_decode(r[5])), 2),
            "user_id": r[6]
        })
    
    return render_template(
        "admin_dashboard.html",
        students=students,
        faculty=faculty,
        results=results_list,
        total_students=len(students),
        total_faculty=len(faculty),
        total_results=len(results_list)
    )


# ---------------- DELETE RESULT (ADMIN ONLY) ----------------
@app.route('/admin/delete_result/<int:result_id>', methods=['POST'])
def delete_result(result_id):
    # Check if user is Admin
    if 'user_id' not in session or session.get('role') != 'Admin':
        abort(403)
    
    if not has_access(session.get('role'), 'delete_results'):
        abort(403)
    
    import sqlite3
    
    conn = sqlite3.connect("database.db")
    cur = conn.cursor()
    
    # Delete the result
    cur.execute("DELETE FROM results WHERE id = ?", (result_id,))
    conn.commit()
    conn.close()
    
    print(f"[SUCCESS] Admin deleted result ID: {result_id}")
    
    return redirect('/admin_dashboard')


#----------------------------------------
@app.route('/logout')
def logout():
    session.clear()     # 🔐 clears login, role, user_id, etc.
    return redirect('/login')


# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(debug=True)
