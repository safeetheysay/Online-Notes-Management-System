from flask import Flask, render_template, redirect, request, url_for, session, flash, send_from_directory, jsonify
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash
from uuid import uuid4
from datetime import datetime
from functools import wraps
from PIL import Image
import os
import mysql.connector
import json

app = Flask(__name__)
app.secret_key = "secret123"


app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024
app.config['ALLOWED_EXTENSIONS'] = {'png', 'jpg', 'jpeg', 'gif'}


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="online_notes_management"
    )

def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if 'user_id' not in session:
            flash("Please login to access this page.")
            return redirect(url_for('user_login'))
        return f(*args, **kwargs)
    return wrapper


@app.before_request
def ensure_guest_id():
    guest_id = request.cookies.get('guest_id')
    if guest_id:
        session['guest_id'] = guest_id
    elif 'guest_id' not in session:
        session['guest_id'] = f"guest_{uuid4().hex}"

@app.after_request
def set_guest_cookie(response):
    if 'guest_id' in session:
        response.set_cookie('guest_id', session['guest_id'], max_age=30*24*60*60)
    return response


@app.route('/')
def index():
    return render_template('index.html',register=True, welcome=True)

@app.route('/guest')
def guest_dashboard():
    return render_template('Guest_Mode.html', home=True, register=True)


# @app.route('/guest')
# def guest_dashboard():
#     guest_id = session.get('guest_id')
#     if not guest_id:
#         flash("Guest session not found")
#         return redirect(url_for('index'))

#     conn = get_db_connection()
#     cursor = conn.cursor(dictionary=True)
#     cursor.execute("SELECT * FROM guest_notes WHERE guest_id=%s ORDER BY uploaded_at DESC", (guest_id,))
#     notes = cursor.fetchall()
#     cursor.close()
#     conn.close()

#     for n in notes:
#         if n.get('checklist'):
#             try:
#                 n['checklist'] = json.loads(n['checklist'])
#             except:
#                 n['checklist'] = []
#         n['image'] = url_for('guest_file', filename=n['filename']) if n.get('filename') else None

#     return render_template('Guest_Mode.html',home=True, register=True, notes=notes)

# @app.route('/guest/uploads/<filename>')
# def guest_file(filename):
#     guest_folder = os.path.join(app.config['UPLOAD_FOLDER'], 'guest')
#     return send_from_directory(guest_folder, filename)


# @app.route("/guest/notes", methods=["POST"])
# def add_note():
#     guest_id = session.get('guest_id')
#     if not guest_id:
#         return jsonify({"error": "Guest session not found"}), 403

#     try:
#         data = request.get_json(force=True)
#         note_type = data.get("type", "text")
#         title = data.get("title", "")
#         content = data.get("content", "")
#         color = data.get("color")
#         checklist = data.get("checklist")
#         filename = data.get("filename")
#         timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

#         conn = get_db_connection()
#         cursor = conn.cursor()
#         cursor.execute(
#             "INSERT INTO guest_notes (guest_id, type, title, content, filename, checklist, color, uploaded_at) "
#             "VALUES (%s,%s,%s,%s,%s,%s,%s,%s)",
#             (guest_id, note_type, title, content, filename, json.dumps(checklist) if checklist else None, color, timestamp)
#         )
#         conn.commit()
#         note_id = cursor.lastrowid
#         cursor.close()
#         conn.close()

#         return jsonify({
#             "id": note_id,
#             "type": note_type,
#             "title": title,
#             "content": content,
#             "checklist": checklist or [],
#             "color": color,
#             "image": f"/guest/uploads/{filename}" if filename else None,
#             "timestamp": timestamp
#         })
#     except Exception as e:
#         print("Error creating note:", e)
#         return jsonify({"error": str(e)}), 500

# @app.route("/guest/notes/<int:note_id>", methods=["PUT"])
# def update_guest_note(note_id):
#     guest_id = session.get('guest_id')
#     if not guest_id:
#         return jsonify({"error": "Guest session not found"}), 403

#     data = request.get_json()
#     note_type = data.get("type", "text")
#     title = data.get("title", "")
#     content = data.get("content", "")
#     color = data.get("color")
#     checklist = data.get("checklist")
#     filename = data.get("filename")
#     timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

#     conn = get_db_connection()
#     cursor = conn.cursor()
#     cursor.execute(
#         "UPDATE guest_notes SET type=%s, title=%s, content=%s, filename=%s, checklist=%s, color=%s, uploaded_at=%s "
#         "WHERE id=%s AND guest_id=%s",
#         (note_type, title, content, filename, json.dumps(checklist) if checklist else None, color, timestamp, note_id, guest_id)
#     )
#     conn.commit()
#     cursor.close()
#     conn.close()
#     return jsonify({"success": True})

# @app.route("/guest/notes/<int:note_id>", methods=["DELETE"])
# def delete_note(note_id):
#     guest_id = session.get('guest_id')
#     if not guest_id:
#         return jsonify({"error": "Guest session not found"}), 403

#     conn = get_db_connection()
#     cursor = conn.cursor(dictionary=True)
#     cursor.execute("SELECT * FROM guest_notes WHERE id=%s AND guest_id=%s", (note_id, guest_id))
#     note = cursor.fetchone()
#     if note:
#         if note.get('filename'):
#             file_path = os.path.join(app.config['UPLOAD_FOLDER'], 'guest', note['filename'])
#             if os.path.exists(file_path):
#                 os.remove(file_path)
#         cursor.execute("DELETE FROM guest_notes WHERE id=%s AND guest_id=%s", (note_id, guest_id))
#         conn.commit()
#     cursor.close()
#     conn.close()
#     return jsonify({"success": True})

# @app.route("/guest/upload_image", methods=["POST"])
# def upload_guest_image():
#     guest_id = session.get('guest_id')
#     if not guest_id:
#         return jsonify({"error": "Guest session not found"}), 403

#     if 'note_file' not in request.files:
#         return jsonify({"error": "No file uploaded"}), 400

#     file = request.files['note_file']
#     if file.filename == '' or not allowed_file(file.filename):
#         return jsonify({"error": "Invalid file"}), 400

#     guest_folder = os.path.join(app.config['UPLOAD_FOLDER'], 'guest')
#     os.makedirs(guest_folder, exist_ok=True)

#     unique_filename = f"{guest_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{secure_filename(file.filename)}"
#     filepath = os.path.join(guest_folder, unique_filename)
#     file.save(filepath)

#     try:
#         img = Image.open(filepath)
#         img.thumbnail((800, 800))
#         img.save(filepath)
#     except:
#         pass

#     return jsonify({"filename": unique_filename, "url": url_for('guest_file', filename=unique_filename)})


# These Routes are Commented out because the Guest Mode is now using cookies , if u want it to use database , uncomment these routes and create a DB Table named "guest_notes" 



@app.route('/register_user', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        phone = request.form.get('phone', '').strip()      # ✅ added
        cnic = request.form.get('cnic', '').strip()  

        
        if not username or not email or not password:
            flash("Username, email, and password are required")
            return redirect(url_for('register'))

        
        mydb = get_db_connection()
        mycursor = mydb.cursor(dictionary=True)

        
        mycursor.execute("SELECT * FROM users WHERE username = %s", (username,))
        if mycursor.fetchone():
            flash("Username already exists")
            return redirect(url_for('register'))

        
        mycursor.execute("SELECT * FROM users WHERE email = %s", (email,))
        if mycursor.fetchone():
            flash("Email already exists")
            return redirect(url_for('register'))

        
        picture_path = None
        if 'picture' in request.files:
            file = request.files['picture']

            if file and file.filename != '' and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                unique_filename = f"{username}_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{filename}"

                upload_folder = os.path.join('static', 'uploads', 'users')
                os.makedirs(upload_folder, exist_ok=True)

                save_path = os.path.join(upload_folder, unique_filename)
                file.save(save_path)

                
                try:
                    img = Image.open(save_path)
                    img.thumbnail((500, 500))
                    img.save(save_path)
                except Exception as e:
                    print("Image resize failed:", e)

                picture_path = f"uploads/users/{unique_filename}"

        
        hashed_password = generate_password_hash(password)

        
        sql = "INSERT INTO users (username, email, password, picture, phone,cnic) VALUES (%s, %s,%s, %s, %s, %s)"
        mycursor.execute(sql, (username, email, hashed_password, picture_path,cnic,phone))
        mydb.commit()

        mycursor.close()
        mydb.close()

        flash("Registration successful!")
        return redirect(url_for('user_login'))

    return render_template('RegUser.html', home=True)
 

@app.route('/admin_dashboard')
@login_required
def admin_profile():
    if session.get('role') != 'admin':
        flash("⚠️ Only admins can access the dashboard!")
        return redirect(url_for('admin_login'))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
        
    cursor.execute("SELECT * FROM users WHERE id=%s", (session['user_id'],))
    admin = cursor.fetchone()

    cursor.close()
    conn.close()

    return render_template(
        'AdminHome.html',
        admin=admin, manage_user=True)
        
@app.route('/user_login', methods=['GET', 'POST'])
def user_login():
    if request.method == 'POST':
        identifier = request.form.get('identifier')
        password = request.form.get('password')

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        
        cursor.execute(
            "SELECT * FROM users WHERE username=%s OR email=%s",
            (identifier, identifier)
        )
        user = cursor.fetchone()

        cursor.close()
        conn.close()

        
        if not user or not check_password_hash(user['password'], password):
            flash("Invalid username or password")
            return redirect(url_for('user_login'))

        
        picture = user.get('picture')
        if picture:
            
            if picture.startswith("/"):
                picture = picture[1:]

        
        session.clear()
        session.update({
            'user_id': user['id'],
            'username': user['username'],
            'email': user['email'],
            'role': user['role'],
            'picture': picture,
                'phone': user.get('phone', ''),   
                'cnic': user.get('cnic', '') 
        })
        session.modified = True

        flash("Login successful!")
        return redirect(url_for('user_profile'))

    return render_template('user_login.html', register=True, home=True)




@app.route('/admin_login', methods=['GET','POST'])
def admin_login():
    if request.method=='POST':
        identifier = request.form.get('identifier')
        password = request.form.get('password')

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE (username=%s OR email=%s) AND role='admin'", (identifier, identifier))
        admin = cursor.fetchone()
        cursor.close()
        conn.close()

        if admin and check_password_hash(admin['password'], password):
            session.update({
                'user_id': admin['id'],
                'username': admin['username'],
                'email': admin['email'],
                'role': admin['role']
            })
            flash("Login successful!")
            return redirect(url_for('admin_profile'))
        flash("Invalid admin username or password")
    return render_template('admin_login.html',register=True,home=True)


@app.route('/update_profile', methods=['GET', 'POST'])
def user_settings():
    
    if 'user_id' not in session or session.get('role') != 'user':
        return redirect(url_for('user_login'))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM users WHERE id=%s", (session['user_id'],))
    user = cursor.fetchone()
    cursor.close()
    conn.close()

    if not user:
        flash("❌ User not found")
        return redirect(url_for('user_login'))

    
    for key, value in user.items():
        if value is None:
            user[key] = ""

    if request.method == 'POST':
        
        if 'remove_picture' in request.form:
            if user['picture']:
                old_image_path = os.path.join('static', user['picture'])
                if os.path.exists(old_image_path):
                    os.remove(old_image_path)
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("UPDATE users SET picture='' WHERE id=%s", (session['user_id'],))
            conn.commit()
            cursor.close()
            conn.close()
            session['picture'] = ''
            flash("✅ Profile picture removed successfully!")
            return redirect(url_for('user_settings'))

        
        user_id = session['user_id']
        username = request.form.get('username', user['username']).strip()
        email = request.form.get('email', user['email']).strip()
        phone = request.form.get('phone', user.get('phone', '')).strip()
        cnic = request.form.get('cnic', user.get('cnic', '')).strip()
        current_password = request.form.get('current_password', '')
        new_password = request.form.get('new_password', '')
        confirm_password = request.form.get('confirm_password', '')

        picture_path = user['picture']

        
        if 'picture' in request.files:
            file = request.files['picture']
            if file and file.filename != '' and allowed_file(file.filename):
                if user['picture']:
                    old_image_path = os.path.join('static', user['picture'])
                    if os.path.exists(old_image_path):
                        os.remove(old_image_path)

                filename = secure_filename(file.filename)
                unique_filename = f"{username}_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{filename}"
                filepath = os.path.join('static/uploads/users', unique_filename)
                os.makedirs(os.path.dirname(filepath), exist_ok=True)
                file.save(filepath)

                try:
                    img = Image.open(filepath)
                    img.thumbnail((500, 500))
                    img.save(filepath)
                except:
                    pass

                picture_path = f"uploads/users/{unique_filename}"

        
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT * FROM users WHERE (username=%s OR email=%s) AND id != %s",
            (username, email, user_id)
        )
        if cursor.fetchone():
            flash("❌ Username or Email already exists! Choose another username/email")
            cursor.close()
            conn.close()
            return redirect(url_for('user_settings'))

        
        cursor.execute(
            "UPDATE users SET username=%s, email=%s, phone=%s, cnic=%s, picture=%s WHERE id=%s",
            (username, email, phone, cnic, picture_path, user_id)
        )

        
        if current_password or new_password or confirm_password:
            if not current_password or not new_password or not confirm_password:
                flash("❌ To change password, all password fields are required")
                cursor.close()
                conn.close()
                return redirect(url_for('user_settings'))

            if not check_password_hash(user['password'], current_password):
                flash("❌ Current password is incorrect")
                cursor.close()
                conn.close()
                return redirect(url_for('user_settings'))

            if new_password != confirm_password:
                flash("❌ New password and confirm password do not match")
                cursor.close()
                conn.close()
                return redirect(url_for('user_settings'))

            hashed_new_password = generate_password_hash(new_password)
            cursor.execute(
                "UPDATE users SET password=%s WHERE id=%s",
                (hashed_new_password, user_id)
            )
            flash("✅ Password updated successfully!")
        else:
            flash("✅ Profile updated successfully!")

        conn.commit()
        cursor.close()
        conn.close()

        
        session['username'] = username
        session['email'] = email
        session['phone'] = phone
        session['cnic'] = cnic
        session['picture'] = picture_path
        session.modified = True

        return redirect(url_for('user_settings'))

    
    if request.args.get('format') == 'json':
        return jsonify({"user": user})

    return render_template('UserSettings.html', user=user, dashboard=True)

@app.route('/admin/manage_users', methods=['GET', 'POST'])
def admin_manage_users():
    if 'user_id' not in session or session.get('role') != 'admin':
        return redirect(url_for('admin_login'))
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM users WHERE role='user' ORDER BY id DESC")
    users = cursor.fetchall()

    conn.close()
    cursor.close()

    return render_template('UserManager.html', admin=True, users=users, Dashboard=True)

@app.route('/admin/delete_user/<int:user_id>', methods=['GET', 'POST'])
def admin_delete_user(user_id):
    if 'user_id' not in session or session.get('role') != 'admin':
        return redirect(url_for('admin_login'))
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute("SELECT * FROM users WHERE id = %s AND role = 'user'", (user_id,))
        user = cursor.fetchone()
        
        if not user:
            flash('User not found!', 'danger')
            return redirect(url_for('admin_manage_users', dashboard=True))
        
        cursor.execute("DELETE FROM user_notes WHERE user_id = %s", (user_id,))
        notes_deleted = cursor.rowcount
        
        cursor.execute("DELETE FROM users WHERE id = %s", (user_id,))
        conn.commit()
        
        flash(f'User "{user["username"]}" and {notes_deleted} notes deleted successfully!', 'success')
        
    except Exception as e:
        conn.rollback()
        flash(f'Error deleting user: {str(e)}', 'danger')
        
    finally:
        conn.close()
        cursor.close()
    
    return redirect(url_for('admin_manage_users', dashboard=True))

@app.route('/admin/update_profile', methods=['POST'])
def admin_update_profile():
    if 'user_id' not in session or session.get('role') != 'admin':
        return redirect(url_for('admin_login'))
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM users WHERE id = %s", (session['user_id'],))
    user = cursor.fetchone()

    if not user:
        flash("❌ User not found")
        cursor.close()
        conn.close()
        return redirect(url_for('admin_login'))
    
    if request.method == 'POST':
        if 'remove_picture' in request.form:
            if user['picture']:
                old_image_path = os.path.join('static', user['picture'])
                if os.path.exists(old_image_path):
                    os.remove(old_image_path)
            cursor.execute("UPDATE users SET picture='' WHERE id=%s", (session['user_id'],))
            session['picture'] = ''
            conn.commit()
            cursor.close()
            conn.close()
            flash("✅ Profile picture removed successfully!")
            return redirect(url_for('admin_profile'))

        user_id = session['user_id']
        username = request.form.get('username', user['username']).strip()
        email = request.form.get('email', user['email']).strip()
        phone = request.form.get('phone', user.get('phone', '')).strip()
        cnic = request.form.get('cnic', user.get('cnic', '')).strip()
        current_password = request.form.get('current_password', '')
        new_password = request.form.get('new_password', '')
        confirm_password = request.form.get('confirm_password', '')

        picture_path = user['picture']

        if 'picture' in request.files:
            file = request.files['picture']
            if file and file.filename != '' and allowed_file(file.filename):
                if user['picture']:
                    old_image_path = os.path.join('static', user['picture'])
                    if os.path.exists(old_image_path):
                        os.remove(old_image_path)
                
                filename = secure_filename(file.filename)
                unique_filename = f"admin_{username}_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{filename}"
                filepath = os.path.join('static/uploads/users', unique_filename)
                os.makedirs(os.path.dirname(filepath), exist_ok=True)
                file.save(filepath)

                try:
                    img = Image.open(filepath)
                    img.thumbnail((500, 500))
                    img.save(filepath)
                except:
                    pass

                picture_path = f"uploads/users/{unique_filename}"

        if username != user['username'] or email != user['email']:
            cursor.execute(
                "SELECT * FROM users WHERE (username=%s OR email=%s) AND id != %s",
                (username, email, user_id)
            )
            if cursor.fetchone():
                flash("❌ Username or Email already exists! Choose another username/email")
                cursor.close()
                conn.close()
                return redirect(url_for('admin_profile'))

        cursor.execute(
            "UPDATE users SET username=%s, email=%s, phone=%s, cnic=%s, picture=%s WHERE id=%s",
            (username, email, phone, cnic, picture_path, user_id)
        )

        if current_password or new_password or confirm_password:
            if not current_password or not new_password or not confirm_password:
                flash("❌ To change password, all password fields are required")
                cursor.close()
                conn.close()
                return redirect(url_for('admin_profile'))

            if not check_password_hash(user['password'], current_password):
                flash("❌ Current password is incorrect")
                cursor.close()
                conn.close()
                return redirect(url_for('admin_profile'))

            if new_password != confirm_password:
                flash("❌ New password and confirm password do not match")
                cursor.close()
                conn.close()
                return redirect(url_for('admin_profile'))

            hashed_new_password = generate_password_hash(new_password)
            cursor.execute(
                "UPDATE users SET password=%s WHERE id=%s",
                (hashed_new_password, user_id)
            )
            flash("✅ Password updated successfully!")
        else:
            flash("✅ Profile updated successfully!")

        session['username'] = username
        session['email'] = email
        session['phone'] = phone
        session['cnic'] = cnic
        session['picture'] = picture_path
        session.modified = True

        conn.commit()
        cursor.close()
        conn.close()
        return redirect(url_for('admin_profile'))

@app.route('/user/uploads/<filename>')
@login_required
def user_file(filename):
    user_folder = os.path.join(app.config['UPLOAD_FOLDER'], 'users')
    return send_from_directory(user_folder, filename)

@app.route('/user_profile')
@login_required
def user_profile():
    user_id = session['user_id']

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    
    cursor.execute("""
        SELECT * FROM user_notes 
        WHERE user_id=%s 
        ORDER BY pinned DESC, uploaded_at DESC
    """, (user_id,))
    notes = cursor.fetchall()

    
    for n in notes:
        if n.get('checklist'):
            try:
                n['checklist'] = json.loads(n['checklist'])
            except:
                n['checklist'] = []
        n['image'] = url_for('user_file', filename=n['filename']) if n.get('filename') else None

    cursor.close()
    conn.close()

    
    return render_template('Profile.html', profile=True, user=user_id, user_notes=notes or [])

@app.route("/user/notes", methods=["POST"])
@login_required
def create_user_note():
    user_id = session['user_id']
    data = request.get_json()
    note_type = data.get("type", "text")
    title = data.get("title", "")
    content = data.get("content", "")
    color = data.get("color")
    checklist = data.get("checklist")
    filename = data.get("filename")
    category = data.get("category", "misc")
    pinned = data.get("pinned", False)
    reminder = data.get("reminder") 
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    
    reminder_datetime = None
    if reminder:
        try:
            reminder_datetime = datetime.fromisoformat(reminder.replace('Z', '+00:00'))
        except ValueError:
            reminder_datetime = None

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO user_notes (user_id, type, title, content, filename, checklist, color, category, pinned, reminder, uploaded_at) "
        "VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
        (user_id, note_type, title, content, filename, json.dumps(checklist) if checklist else None, color, category, pinned, reminder_datetime, timestamp)
    )
    conn.commit()
    note_id = cursor.lastrowid
    cursor.close()
    conn.close()

    return jsonify({
        "id": note_id,
        "type": note_type,
        "title": title,
        "content": content,
        "checklist": checklist or [],
        "color": color,
        "filename": filename,
        "category": category,
        "pinned": pinned,
        "reminder": reminder,
        "timestamp": timestamp
    })

@app.route("/user/notes/<int:note_id>", methods=["PUT"])
@login_required
def update_user_note(note_id):
    user_id = session['user_id']
    data = request.get_json()
    note_type = data.get("type", "text")
    title = data.get("title", "")
    content = data.get("content", "")
    color = data.get("color")
    checklist = data.get("checklist")
    filename = data.get("filename")
    category = data.get("category", "misc")
    pinned = data.get("pinned", False)
    reminder = data.get("reminder") 
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    
    reminder_datetime = None
    if reminder:
        try:
            reminder_datetime = datetime.fromisoformat(reminder.replace('Z', '+00:00'))
        except ValueError:
            reminder_datetime = None

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE user_notes SET type=%s, title=%s, content=%s, filename=%s, checklist=%s, color=%s, category=%s, pinned=%s, reminder=%s, uploaded_at=%s "
        "WHERE id=%s AND user_id=%s",
        (note_type, title, content, filename, json.dumps(checklist) if checklist else None, color, category, pinned, reminder_datetime, timestamp, note_id, user_id)
    )
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({"success": True})

@app.route("/user/notes/<int:note_id>", methods=["DELETE"])
@login_required
def delete_user_note(note_id):
    user_id = session['user_id']
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM user_notes WHERE id=%s AND user_id=%s", (note_id, user_id))
    note = cursor.fetchone()
    if note and note.get('filename'):
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], 'users', note['filename'])
        if os.path.exists(file_path):
            os.remove(file_path)
    cursor.execute("DELETE FROM user_notes WHERE id=%s AND user_id=%s", (note_id, user_id))
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({"success": True})

@app.route("/user/upload_image", methods=["POST"])
@login_required
def upload_user_image():
    user_id = session['user_id']
    if 'note_file' not in request.files:
        return jsonify({"error":"No file uploaded"}), 400

    file = request.files['note_file']
    if file.filename == '' or not allowed_file(file.filename):
        return jsonify({"error":"Invalid file"}), 400

    user_folder = os.path.join(app.config['UPLOAD_FOLDER'], 'users')
    os.makedirs(user_folder, exist_ok=True)
    unique_filename = f"{user_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{secure_filename(file.filename)}"
    filepath = os.path.join(user_folder, unique_filename)
    file.save(filepath)

    try:
        img = Image.open(filepath)
        img.thumbnail((800,800))
        img.save(filepath)
    except:
        pass

    return jsonify({"filename": unique_filename})

@app.route('/delete_account', methods=['POST'])
def delete_account():
    if 'user_id' not in session:
        flash("You must be logged in to delete your account.")
        return redirect(url_for('user_login'))

    user_id = session['user_id']
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM user_notes WHERE user_id = %s", (user_id,))
    cursor.execute("DELETE FROM users WHERE id = %s", (user_id,))
    conn.commit()

    cursor.close()
    conn.close()

    session.clear()
    flash("Your account has been deleted.")
    return redirect(url_for('user_login'))

@app.route('/logout')
@login_required
def logout():
    role = session.get('role')
    session.clear()
    if role == 'admin':
        return redirect(url_for('admin_login'))
    elif role == 'user':
        return redirect(url_for('user_login'))
    return redirect(url_for('index'))


if __name__ == "__main__":
    app.run(debug=True)