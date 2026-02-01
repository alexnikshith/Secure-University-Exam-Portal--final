import email
import sqlite3, hashlib, os, random, time
from flask import Blueprint, request, session, redirect, render_template
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart


# Create Blueprint
auth = Blueprint('auth', __name__)
# Database connection
def db():
    return sqlite3.connect("database.db")
#hashing
def hash_password(password, salt):
    return hashlib.sha256((password + salt).encode()).hexdigest()
def generate_otp():
    return str(random.randint(100000, 999999))
# ---------------- REGISTER ----------------
@auth.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        u = request.form['username']
        e = request.form['email']
        p = request.form['password']
        r = request.form['role']

        salt = os.urandom(16).hex() #salt generation
        h = hash_password(p, salt)

        con = db()
        cur = con.cursor()
        cur.execute(
            "INSERT INTO users (username, email, password_hash, salt, role) VALUES (?,?,?,?,?)",
            (u, e, h, salt, r)
        )
        con.commit()
        con.close()

        return redirect('/login')

    return render_template('register.html')


# ---------------- LOGIN ----------------
@auth.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        u = request.form.get('username')
        p = request.form.get('password')

        con = db()
        cur = con.cursor()
        cur.execute(
            "SELECT id, email, password_hash, salt, role FROM users WHERE username=?",
            (u,)
        )
        user = cur.fetchone()
        con.close()

        if user:
            uid, email, ph, salt, role = user

            if hash_password(p, salt) == ph:
                otp = generate_otp()

                session.clear()
                session['otp'] = otp
                session['user_id'] = uid
                session['username'] = u
                session['email'] = email
                session['role'] = role
                session['time'] = time.time()

                send_otp_email(email, otp)

                session['otp'] = otp
                session['otp_user'] = email

                return redirect('/otp')

        return render_template('login.html')

    return render_template('login.html')


# ---------------- OTP ----------------
@auth.route('/otp', methods=['GET', 'POST'])
def otp():
    if request.method == 'POST':
        entered = request.form.get('otp')

        if (
            entered == session.get('otp') and
            time.time() - session.get('time', 0) < 300
        ):
            print(f"[SUCCESS] OTP Verified! User ID: {session.get('user_id')}")
            # Role-based redirect
            if session.get('role') == 'Admin':
                return redirect('/admin_dashboard')
            elif session.get('role') in ['Teacher', 'Faculty']:
                return redirect('/teacher_dashboard')
            else:
                return redirect('/dashboard')
        print("OTP FAILED")
    return render_template('otp.html')
#-------------------otp_mail----------------------
def send_otp_email(to_email, otp):
    sender_email = "nikshithgurram2006@gmail.com"
    sender_password = "gwag nodd pcpa kxkr"  # Gmail App Password

    subject = "Secure Exam Portal - OTP Verification"
    body = f"""
Hello,

Your One-Time Password (OTP) is:

{otp}

This OTP is valid for 5 minutes.

If you did not request this, please ignore.

Regards,
Secure Exam Portal Team
"""

    try:
        print(f"\n[EMAIL] Attempting to send OTP to: {to_email}")
        print(f"OTP Code: {otp}")
        
        msg = MIMEMultipart()
        msg["From"] = sender_email
        msg["To"] = to_email
        msg["Subject"] = subject
        msg.attach(MIMEText(body, "plain"))

        print("Connecting to Gmail SMTP server...")
        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()
        
        print("Logging in...")
        server.login(sender_email, sender_password)
        
        print("Sending email...")
        server.send_message(msg)
        server.quit()
        
        print(f"[SUCCESS] OTP email sent successfully to {to_email}\n")
        
    except smtplib.SMTPAuthenticationError as e:
        print(f"\n[ERROR] EMAIL ERROR - Authentication Failed!")
        print(f"   This usually means:")
        print(f"   1. The email password is incorrect")
        print(f"   2. You need to use an 'App Password' instead of your regular Gmail password")
        print(f"   3. 2-Step Verification must be enabled on your Google account")
        print(f"\n   Error details: {e}\n")
        
    except smtplib.SMTPException as e:
        print(f"\n[ERROR] EMAIL ERROR - SMTP Error: {e}\n")
        
    except Exception as e:
        print(f"\n[ERROR] EMAIL ERROR - Unexpected error: {e}\n")
        import traceback
        traceback.print_exc()

