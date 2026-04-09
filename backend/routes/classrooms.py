import string
import random
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, User, Classroom, Enrollment

classrooms_bp = Blueprint("classrooms", __name__, url_prefix="/api/classrooms")


def generate_code(length=6):
    chars = string.ascii_uppercase + string.digits
    while True:
        code = "".join(random.choices(chars, k=length))
        if not Classroom.query.filter_by(code=code).first():
            return code


@classrooms_bp.route("", methods=["GET"])
@jwt_required()
def list_classrooms():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)

    if not user:
        return jsonify({"error": "User not found"}), 404

    if user.role == "teacher":
        classrooms = Classroom.query.filter_by(teacher_id=user_id).order_by(Classroom.created_at.desc()).all()
    else:
        enrolled_ids = [e.classroom_id for e in Enrollment.query.filter_by(user_id=user_id).all()]
        classrooms = Classroom.query.filter(Classroom.id.in_(enrolled_ids)).order_by(Classroom.created_at.desc()).all()

    return jsonify({
        "classrooms": [c.to_dict(include_teacher=True) for c in classrooms],
    }), 200


@classrooms_bp.route("", methods=["POST"])
@jwt_required()
def create_classroom():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)

    if not user or user.role != "teacher":
        return jsonify({"error": "Only teachers can create classrooms"}), 403

    data = request.get_json()
    if not data:
        return jsonify({"error": "Request body is required"}), 400

    name = data.get("name", "").strip()
    description = data.get("description", "").strip()

    if not name:
        return jsonify({"error": "Classroom name is required"}), 400

    classroom = Classroom(
        name=name,
        description=description,
        code=generate_code(),
        teacher_id=user_id,
    )
    db.session.add(classroom)
    db.session.commit()

    return jsonify({
        "message": "Classroom created",
        "classroom": classroom.to_dict(include_teacher=True),
    }), 201


@classrooms_bp.route("/<int:classroom_id>", methods=["GET"])
@jwt_required()
def get_classroom(classroom_id):
    user_id = int(get_jwt_identity())
    classroom = Classroom.query.get(classroom_id)

    if not classroom:
        return jsonify({"error": "Classroom not found"}), 404

    # Check access: teacher or enrolled student
    if classroom.teacher_id != user_id:
        enrollment = Enrollment.query.filter_by(user_id=user_id, classroom_id=classroom_id).first()
        if not enrollment:
            return jsonify({"error": "You are not a member of this classroom"}), 403

    return jsonify({
        "classroom": classroom.to_dict(include_teacher=True),
        "students": [e.to_dict() for e in classroom.enrollments],
    }), 200


@classrooms_bp.route("/join", methods=["POST"])
@jwt_required()
def join_classroom():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)

    if not user:
        return jsonify({"error": "User not found"}), 404

    data = request.get_json()
    if not data:
        return jsonify({"error": "Request body is required"}), 400

    code = data.get("code", "").strip().upper()
    if not code:
        return jsonify({"error": "Classroom code is required"}), 400

    classroom = Classroom.query.filter_by(code=code).first()
    if not classroom:
        return jsonify({"error": "Classroom not found. Check the code and try again."}), 404

    if classroom.teacher_id == user_id:
        return jsonify({"error": "You are the teacher of this classroom"}), 400

    existing = Enrollment.query.filter_by(user_id=user_id, classroom_id=classroom.id).first()
    if existing:
        return jsonify({"error": "You are already enrolled in this classroom"}), 409

    enrollment = Enrollment(user_id=user_id, classroom_id=classroom.id)
    db.session.add(enrollment)
    db.session.commit()

    return jsonify({
        "message": f"Successfully joined {classroom.name}",
        "classroom": classroom.to_dict(include_teacher=True),
    }), 200
