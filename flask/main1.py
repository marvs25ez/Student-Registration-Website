from flask import Flask, request, jsonify, render_template
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

# Configure the database connection
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+mysqlconnector://root:Marvs%402444@localhost:3306/pythondb1'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Model for student registration
class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), nullable=False)
    institute = db.Column(db.String(100), nullable=False)
    course = db.Column(db.String(100), nullable=False)

# --- WEB ROUTES ---
@app.route("/")
@app.route("/enter")
def getHome():
    return render_template('home.html')

@app.route('/students', methods=['GET'])
def view_students():
    return render_template('students.html')

@app.route('/register', methods=['GET', 'POST'])
def register_student():
    if request.method == 'POST':
        return add_student()
    return render_template('register.html')

# --- REST API ENDPOINTS ---

# CREATE: Add a new student (handles both form and JSON data)
@app.route('/api/students', methods=['POST'])
def add_student():
    # Handle both form data and JSON data
    if request.is_json:
        data = request.get_json()
    else:
        data = request.form.to_dict()
    
    # Validation for Status Code 400 (Bad Request)
    if not data or not all(k in data for k in ('name', 'email', 'institute', 'course')):
        return jsonify({'error': 'Missing required fields'}), 400
    
    new_student = Student(name=data['name'], email=data['email'],
                          institute=data['institute'], course=data['course'])
    db.session.add(new_student)
    db.session.commit()
    # Returns 201 Created
    return jsonify({'id': new_student.id, 'message': 'Student added successfully'}), 201

# READ ALL: Get all students
@app.route('/api/students', methods=['GET'])
def get_students_api():
    students = Student.query.all()
    result = [{'id': s.id, 'name': s.name, 'email': s.email,
               'institute': s.institute, 'course': s.course} for s in students]
    return jsonify(result), 200

# READ ONE: Get student by ID (New Feature added for full CRUD)
@app.route('/api/students/<int:id>', methods=['GET'])
def get_student(id):
    student = Student.query.get(id)
    if not student:
        return jsonify({'error': 'Student not found'}), 404
    return jsonify({'id': student.id, 'name': student.name, 'email': student.email}), 200

# UPDATE: Update a student
@app.route('/api/students/<int:id>', methods=['PUT'])
def update_student(id):
    student = Student.query.get(id)
    if not student:
        return jsonify({'error': 'Student not found'}), 404
    
    data = request.get_json()
    student.name = data.get('name', student.name)
    student.email = data.get('email', student.email)
    student.institute = data.get('institute', student.institute)
    student.course = data.get('course', student.course)
    
    db.session.commit()
    return jsonify({'message': 'Student updated successfully'}), 200

# DELETE: Remove a student
@app.route('/api/students/<int:id>', methods=['DELETE'])
def delete_student(id):
    student = Student.query.get(id)
    if not student:
        return jsonify({'error': 'Student not found'}), 404
    
    db.session.delete(student)
    db.session.commit()
    return jsonify({'message': 'Student deleted successfully'}), 200

if __name__ == "__main__":
    app.run(debug=True)