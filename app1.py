from flask import Flask, render_template, request, redirect, url_for, flash, make_response
from flask_mail import Mail, Message
import pymysql
import datetime
from xhtml2pdf import pisa
from io import BytesIO

app = Flask(__name__)
app.secret_key = "supersecretkey"

# ---------------- Mail Config ----------------
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USE_SSL'] = False
app.config['MAIL_USERNAME'] = 'sharmavinit7348@gmail.com'  # Admin email
app.config['MAIL_PASSWORD'] = 'kiywexgoscqcbobf'           # App password

mail = Mail(app)

# ---------- Database Connection ----------
def get_db_connection():
    return pymysql.connect(
        host="localhost",
        user="root",
        password="",
        database="client_db",
        cursorclass=pymysql.cursors.DictCursor
    )

# ---------- Create table if not exists ----------
def create_table():
    conn = get_db_connection()
    with conn.cursor() as cursor:
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sidhu (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                address VARCHAR(255),
                email VARCHAR(100),
                phone VARCHAR(20),
                event VARCHAR(100),
                subject VARCHAR(255),
                message TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()
    conn.close()

create_table()

# ---------- Insert client ----------
def insert_client(name, address, email, phone, event, subject, message_text):
    try:
        conn = get_db_connection()
        with conn.cursor() as cursor:
            cursor.execute("""
                INSERT INTO sidhu (name, address, email, phone, event, subject, message)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (name, address, email, phone, event, subject, message_text))
            conn.commit()
        conn.close()
        print("✅ Data inserted successfully")
        return True
    except Exception as e:
        print("DB Insert Error:", e)
        return False

# ---------- Routes ----------
@app.route('/')
def home():
    return render_template("home.html")

@app.route('/gallery')
def gallery():
    return render_template("gallery.html")

@app.route('/about')
def about():
    return render_template("about.html")

@app.route('/services')
def services():
    return render_template("services.html")

@app.route('/travel')
def travel():
    return render_template("travel.html")

@app.route('/portrait')
def portrait():
    return render_template("portrait.html")

@app.route('/wedding')
def wedding():
    return render_template("wedding.html")

@app.route('/nature')
def nature():
    return render_template("nature.html")

@app.route('/commercial')
def commercial():
    return render_template("commercial.html")

@app.route('/event')
def event():
    return render_template("event.html")



# Contact Route (GET & POST)
@app.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == "POST":
        name = request.form.get("name")
        address = request.form.get("address")
        email = request.form.get("email")
        phone = request.form.get("phone")
        event = request.form.get("event")
        subject = request.form.get("subject")
        message_text = request.form.get("message")

        # Insert into DB
        if not insert_client(name, address, email, phone, event, subject, message_text):
            flash("Server busy, please try again.", "danger")
            return redirect(url_for("contact"))

        # Send email to client
        try:
            msg = Message(
                subject="Thank you for contacting us",
                sender=app.config['MAIL_USERNAME'],
                recipients=[email]
            )
            msg.body = f"""Hello {name},

Thank you for contacting us. Here are the details you submitted:

Name: {name}
Address: {address}
Email: {email}
Phone: {phone}
Event: {event}
Subject: {subject}
Message: {message_text}

We will contact you shortly.

Best Regards,
Admin Team
Everlight Photography
"""
            mail.send(msg)
            flash("Form submitted successfully! An email has been sent to you.", "success")
        except Exception as e:
            print("Mail Send Error:", e)
            flash(f"Form submitted but email failed: {str(e)}", "warning")

        return redirect(url_for("contact"))

    return render_template("contact.html")

# View Clients
@app.route("/view")
def view_clients():
    conn = get_db_connection()
    with conn.cursor() as cursor:
        cursor.execute("SELECT * FROM sidhu ORDER BY created_at DESC")
        clients = cursor.fetchall()
    conn.close()
    return render_template("view.html", clients=clients)

# Delete Client
@app.route("/delete/<int:client_id>")
def delete_client(client_id):
    try:
        conn = get_db_connection()
        with conn.cursor() as cursor:
            cursor.execute("DELETE FROM sidhu WHERE id=%s", (client_id,))
            conn.commit()
        conn.close()
        flash("Client deleted successfully.", "success")
    except Exception as e:
        flash(f"Error deleting client: {e}", "danger")
    return redirect(url_for("view_clients"))

# ---------- Generate PDF ----------
@app.route("/view/pdf")
def view_clients_pdf():
    conn = get_db_connection()
    with conn.cursor() as cursor:
        cursor.execute("SELECT * FROM sidhu ORDER BY created_at DESC")
        clients = cursor.fetchall()
    conn.close()

    html = render_template("view_pdf_two_column.html", clients=clients, now=datetime.datetime.now())

    result = BytesIO()
    pisa_status = pisa.CreatePDF(html, dest=result)
    if pisa_status.err:
        return "Error generating PDF"

    response = make_response(result.getvalue())
    response.headers["Content-Type"] = "application/pdf"
    response.headers["Content-Disposition"] = "inline; filename=clients_two_column.pdf"
    return response

if __name__ == "__main__":
    app.run(debug=True)
