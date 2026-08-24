from flask import Flask, render_template, request, redirect, send_file, url_for, session, jsonify
from flask_mysqldb import MySQL
from werkzeug.security import generate_password_hash, check_password_hash
import yaml
from flask import flash
import joblib
import matplotlib.pyplot as plt
import numpy as np
import os
from io import BytesIO
import base64
import pandas as pd
from flask import Flask, render_template, request
import pandas as pd
import pickle
import matplotlib.pyplot as plt
import io
import base64
app = Flask(__name__)

# Load database configuration
config = {
    'MYSQL_HOST': 'localhost',
    'MYSQL_USER': 'root',
    'MYSQL_PASSWORD': 'ROOT',
    'MYSQL_DB': 'student_db'
}

app.config.update(config)
app.secret_key = 'your_secret_key'

mysql = MySQL(app)



# Load trained model
model_path = "academic_performance_rf_model.pkl"
if os.path.exists(model_path):
    model = joblib.load(model_path)
else:
    model = None

# Load dataset
dataset_path = "academic_performance_dataset_updated.xlsx"
df = pd.read_excel(dataset_path)
if os.path.exists(dataset_path):
    df = pd.read_excel(dataset_path)
else:
    df = None

# Admin default credentials
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = generate_password_hash("admin")

# Home Page
@app.route('/')
def index():
    return render_template('index.html')

# Student Registration
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        student_id = request.form['student_id']
        password = generate_password_hash(request.form['password'])
        full_name = request.form['full_name']
        dob = request.form['date_of_birth']
        gender = request.form['gender']
        email = request.form['email']
        phone = request.form['phone_number']
        branch = request.form['branch']
        
        cur = mysql.connection.cursor()
        cur.execute("INSERT INTO students (student_id, password, full_name, date_of_birth, gender, email, phone_number, branch) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
                    (student_id, password, full_name, dob, gender, email, phone, branch))
        mysql.connection.commit()
        cur.close()
        
        return redirect(url_for('login'))
    return render_template('register.html')

# Student Login
# Role-Based Login
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        role = request.form['role']
        username = request.form['username']
        password = request.form['password']
        
        if role == 'admin':
            if username == "admin" and check_password_hash(ADMIN_PASSWORD, password):
                session['admin'] = username
                return redirect(url_for('admin_dashboard'))
            else:
                return jsonify({"message": "Invalid admin credentials!"}), 401
        elif role == 'student':
            cur = mysql.connection.cursor()
            cur.execute("SELECT password FROM students WHERE student_id = %s", (username,))
            user = cur.fetchone()
            cur.close()
            
            if user and check_password_hash(user[0], password):
                session['student'] = username
                return redirect(url_for('student_dashboard'))
            else:
                return jsonify({"message": "Invalid student credentials!"}), 401
    return render_template('login.html')

# Admin Login
@app.route('/admin_login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session['admin'] = username
            return redirect(url_for('admin_dashboard'))
        else:
            return jsonify({"message": "Invalid admin credentials!"}), 401
    return render_template('admin.html')

# Admin - Dashboard
@app.route('/admin_dashboard')
def admin_dashboard():
    if 'admin' not in session:
        return redirect(url_for('admin_login'))
    return render_template('admin_dashboard.html')

# Admin - Manage Student Data
@app.route('/manage_students')
def manage_students():
    if 'admin' not in session:
        return jsonify({"message": "Unauthorized!"}), 403
    
    cur = mysql.connection.cursor()
    cur.execute("SELECT student_id, full_name, date_of_birth, gender, email, phone_number, branch FROM students")
    students = cur.fetchall()
    cur.close()
    
    return render_template('manage_students.html', students=students)



@app.route('/configure_attendance', methods=['GET', 'POST'])
def configure_attendance():
    student_ids = df["Student_ID"].unique().tolist()
    selected_student = request.form.get("student_id")
    predictions = None
    img_url = None
    show_labels = False
    labels = None
    color = None

    if request.method == "POST":
        # Ensure correct features are used
        expected_features = ['Attendance (%)', 'Mid Exam Marks', 'Quiz Marks', 
                             'Assignment Marks', 'Final Exam Marks', 'Internal Marks', 'Total Marks']

        if selected_student == "all":
            data_to_predict = df[expected_features]
        else:
            student_data = df[df["Student_ID"] == int(selected_student)]
            data_to_predict = student_data[expected_features]

        # Predict attendance & performance indicators
        predictions = model.predict(data_to_predict)

        # Function to determine color dynamically
        def get_color(score):
            if score <= 50:
                return "red"  # Low performance
            elif 51 <= score <= 75:
                return "orange"  # Medium performance
            else:
                return "green"  # High performance

        # Handle individual student case
        if selected_student != "all":
            color = get_color(predictions[0])  # Assign color based on score
            show_labels = True
            labels = f"Predicted Attendance & Performance Score: {predictions[0]:.2f}"

        # Create a Histogram
        plt.figure(figsize=(8, 5))

        if selected_student == "all":
            plt.hist(predictions, bins=10, edgecolor="black", alpha=0.7)
        else:
            plt.hist(predictions, bins=5, edgecolor="black", alpha=0.7, color=color)  # Dynamic color

        plt.xlabel("Predicted Score")
        plt.ylabel("Frequency")
        plt.title("Histogram of Attendance & Performance Predictions")

        # Convert plot to image
        img = io.BytesIO()
        plt.savefig(img, format='png')
        img.seek(0)
        img_url = base64.b64encode(img.getvalue()).decode()

        return render_template('configure_attendance.html', student_ids=student_ids, img_url=img_url, show_labels=show_labels, labels=labels)

    return render_template('configure_attendance.html', student_ids=student_ids, img_url=None, show_labels=False, labels=None)


# Admin - Generate Reports
@app.route('/generate_reports', methods=['GET', 'POST'])
def generate_reports():
    student_ids = df["Student_ID"].unique().tolist()
    selected_student = request.form.get("student_id")
    img_url = None
    pie_chart_url = None
    report_data = None

    if request.method == "POST":
        # Ensure correct features are used
        expected_features = ['Attendance (%)', 'Mid Exam Marks', 'Quiz Marks', 
                             'Assignment Marks', 'Final Exam Marks', 'Internal Marks', 'Total Marks']

        if selected_student == "all":
            data_to_predict = df[expected_features]
            student_labels = df["Student_ID"].astype(str).tolist()
        else:
            student_data = df[df["Student_ID"] == int(selected_student)]
            data_to_predict = student_data[expected_features]
            student_labels = [selected_student]

        # Predict scores using the model
        predictions = model.predict(data_to_predict)

        # Store the report data for display
        report_data = list(zip(student_labels, predictions))

        # Create a Bar Chart
        plt.figure(figsize=(6, 4))
        plt.bar(student_labels, predictions, color="blue")
        plt.xlabel("Student ID")
        plt.ylabel("Predicted Score")
        plt.title("Predicted Academic Performance")
        plt.xticks(rotation=45)

        # Convert Bar Chart to image
        img = io.BytesIO()
        plt.savefig(img, format='png', bbox_inches='tight')
        img.seek(0)
        img_url = base64.b64encode(img.getvalue()).decode()

        # Create a Pie Chart for performance distribution
        plt.figure(figsize=(6, 4))
        categories = ["Low (0-50)", "Medium (51-75)", "High (76-100)"]
        category_counts = [sum(p <= 50 for p in predictions),
                           sum(51 <= p <= 75 for p in predictions),
                           sum(p > 75 for p in predictions)]

        plt.pie(category_counts, labels=categories, autopct='%1.1f%%', colors=["red", "orange", "green"])
        plt.title("Performance Distribution")

        # Convert Pie Chart to image
        img = io.BytesIO()
        plt.savefig(img, format='png', bbox_inches='tight')
        img.seek(0)
        pie_chart_url = base64.b64encode(img.getvalue()).decode()

        return render_template('generate_reports.html', student_ids=student_ids, img_url=img_url, pie_chart_url=pie_chart_url, report_data=report_data)

    return render_template('generate_reports.html', student_ids=student_ids, img_url=None, pie_chart_url=None, report_data=None)

# Route to download report as CSV
@app.route('/download_report')
def download_report():
    output = io.StringIO()
    df.to_csv(output, index=False)
    output.seek(0)
    return send_file(io.BytesIO(output.getvalue().encode()), mimetype="text/csv", as_attachment=True, download_name="student_performance_report.csv")


# Student Dashboard
@app.route('/student_dashboard')
def student_dashboard():
    if 'student' not in session:
        return redirect(url_for('login'))
    return render_template('student_dashboard.html', student_id=session['student'])


# Student - View Performance
@app.route('/student/performance')
def view_performance():
    if 'student' not in session:
        return jsonify({"message": "Unauthorized!"}), 403
    
    student_id = session['student']
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM performance WHERE student_id = %s", (student_id,))
    performance = cur.fetchone()
    cur.close()
    
    return render_template('student_performance.html', performance=performance)

# Admin - Manage Student Data
@app.route('/students')
def get_students():
    if 'admin' not in session:
        return jsonify({"message": "Unauthorized!"}), 403
    
    cur = mysql.connection.cursor()
    cur.execute("SELECT student_id, full_name, date_of_birth, gender, email, phone_number, branch FROM students")
    students = cur.fetchall()
    cur.close()
    
    return render_template('admin.html', students=students)

# Attendance and Performance Graph
@app.route('/student/attendance_performance')
def attendance_performance():
    if 'student' not in session:
        return redirect(url_for('login'))
    
    student_id = int(session['student'])
    if df is not None:
        student_data = df[df['Student_ID'] == student_id]
        if not student_data.empty:
            categories = ['Attendance (%)', 'Mid Exam Marks', 'Quiz Marks', 'Assignment Marks', 'Final Exam Marks']
            values = student_data[categories].values.flatten().tolist()
        else:
            categories, values = [], []
    else:
        categories, values = [], []
    
    # Generate Line Graph
    plt.figure(figsize=(8, 5))
    plt.plot(categories, values, marker='o', linestyle='-', color='blue')
    plt.ylim(0, 100)
    plt.xlabel("Categories")
    plt.ylabel("Values")
    plt.title("Attendance & Performance Overview")
    plt.xticks(rotation=45)
    
    # Save graph to string
    img = BytesIO()
    plt.savefig(img, format='png')
    img.seek(0)
    graph_url = base64.b64encode(img.getvalue()).decode()
    plt.close()
    
    return render_template('student_attendance_performance.html', categories=categories, values=values, graph_url=graph_url)


# Update Attendance
@app.route('/update_attendance', methods=['POST'])
def update_attendance():
    if 'admin' not in session:
        return jsonify({"message": "Unauthorized!"}), 403
    
    student_id = request.form['student_id']
    attendance = request.form['attendance']
    performance = request.form['performance']
    
    cur = mysql.connection.cursor()
    # cur.execute("UPDATE student_data SET attendance = %s, performance = %s WHERE student_id = %s", (attendance, performance, student_id))

    cur.execute("""
    INSERT INTO student_data (student_id, attendance, performance) 
    VALUES (%s, %s, %s) 
    ON DUPLICATE KEY UPDATE attendance = VALUES(attendance), performance = VALUES(performance)
""", (student_id, attendance, performance))

    
    mysql.connection.commit()
    cur.close()
    
    flash("Attendance updated successfully!", "success")
    return redirect(url_for('configure_attendance'))


# Predict Grades and Show Graph
@app.route('/student/predicted_grades')
def predicted_grades():
    if 'student' not in session:
        return redirect(url_for('login'))
    
    student_id = int(session['student'])
    if df is not None and model is not None:
        student_data = df[df['Student_ID'] == student_id]
        if not student_data.empty:
            features = student_data.drop(columns=['Student_ID', 'GPA']).values.reshape(1, -1)
            predicted_gpa = model.predict(features)[0]
        else:
            predicted_gpa = "Student data not found in dataset"
    else:
        predicted_gpa = "Dataset or Model Missing"
    
    # Generate Graph
    plt.figure(figsize=(6, 4))
    plt.bar(["Predicted GPA"], [predicted_gpa], color='blue')
    plt.ylim(0, 10)
    plt.xlabel("Category")
    plt.ylabel("GPA")
    plt.title("Predicted GPA for Student")
    
    # Save graph to string
    img = BytesIO()
    plt.savefig(img, format='png')
    img.seek(0)
    graph_url = base64.b64encode(img.getvalue()).decode()
    plt.close()
    
    return render_template('student_predicted_grades.html', prediction=predicted_gpa, graph_url=graph_url)


# Track Academic Progress
@app.route('/student/academic_progress')
def academic_progress():
    if 'student' not in session:
        return redirect(url_for('login'))
    
    student_id = int(session['student'])
    if df is not None:
        student_data = df[df['Student_ID'] == student_id]
        if not student_data.empty:
            subjects = ['Mid Exam Marks', 'Quiz Marks', 'Assignment Marks', 'Final Exam Marks', 'Internal Marks', 'Total Marks']
            marks = student_data[subjects].values.flatten().tolist()
        else:
            subjects, marks = [], []
    else:
        subjects, marks = [], []
    
    # Generate Pie Chart
    plt.figure(figsize=(7, 7))
    plt.pie(marks, labels=subjects, autopct='%1.1f%%', startangle=140, colors=['blue', 'green', 'red', 'purple', 'orange', 'cyan'])
    plt.title("Academic Progress Distribution")
    
    # Save graph to string
    img = BytesIO()
    plt.savefig(img, format='png')
    img.seek(0)
    graph_url = base64.b64encode(img.getvalue()).decode()
    plt.close()
    
    return render_template('student_academic_progress.html', subjects=subjects, marks=marks, graph_url=graph_url)


# Logout Route
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)
