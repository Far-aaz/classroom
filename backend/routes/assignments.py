from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, User, Classroom, Enrollment, Assignment, Submission

assignments_bp = Blueprint("assignments", __name__)


def _check_classroom_access(user_id, classroom_id):
    """Return (classroom, is_teacher, error_response)."""
    classroom = Classroom.query.get(classroom_id)
    if not classroom:
        return None, False, (jsonify({"error": "Classroom not found"}), 404)

    is_teacher = classroom.teacher_id == user_id
    if not is_teacher:
        enrollment = Enrollment.query.filter_by(user_id=user_id, classroom_id=classroom_id).first()
        if not enrollment:
            return None, False, (jsonify({"error": "You are not a member of this classroom"}), 403)

    return classroom, is_teacher, None


# --- Assignments ---

@assignments_bp.route("/api/classrooms/<int:classroom_id>/assignments", methods=["GET"])
@jwt_required()
def list_assignments(classroom_id):
    user_id = int(get_jwt_identity())
    classroom, is_teacher, error = _check_classroom_access(user_id, classroom_id)
    if error:
        return error

    assignments = (
        Assignment.query
        .filter_by(classroom_id=classroom_id)
        .order_by(Assignment.created_at.desc())
        .all()
    )

    result = []
    for a in assignments:
        data = a.to_dict()
        if not is_teacher:
            # Include student's own submission status
            sub = Submission.query.filter_by(assignment_id=a.id, student_id=user_id).first()
            data["my_submission"] = sub.to_dict() if sub else None
        result.append(data)

    return jsonify({"assignments": result}), 200


@assignments_bp.route("/api/classrooms/<int:classroom_id>/assignments", methods=["POST"])
@jwt_required()
def create_assignment(classroom_id):
    user_id = int(get_jwt_identity())
    classroom, is_teacher, error = _check_classroom_access(user_id, classroom_id)
    if error:
        return error

    if not is_teacher:
        return jsonify({"error": "Only the teacher can create assignments"}), 403

    data = request.get_json()
    if not data:
        return jsonify({"error": "Request body is required"}), 400

    title = data.get("title", "").strip()
    description = data.get("description", "").strip()
    due_date = data.get("due_date")

    if not title:
        return jsonify({"error": "Assignment title is required"}), 400

    from datetime import datetime
    parsed_due = None
    if due_date:
        try:
            parsed_due = datetime.fromisoformat(due_date)
        except ValueError:
            return jsonify({"error": "Invalid due_date format. Use ISO 8601."}), 400

    assignment = Assignment(
        classroom_id=classroom_id,
        title=title,
        description=description,
        due_date=parsed_due,
    )
    db.session.add(assignment)
    db.session.commit()

    return jsonify({
        "message": "Assignment created",
        "assignment": assignment.to_dict(),
    }), 201


# --- Submissions ---

@assignments_bp.route("/api/assignments/<int:assignment_id>/submissions", methods=["GET"])
@jwt_required()
def list_submissions(assignment_id):
    user_id = int(get_jwt_identity())
    assignment = Assignment.query.get(assignment_id)

    if not assignment:
        return jsonify({"error": "Assignment not found"}), 404

    classroom = Classroom.query.get(assignment.classroom_id)
    if not classroom or classroom.teacher_id != user_id:
        return jsonify({"error": "Only the teacher can view submissions"}), 403

    submissions = (
        Submission.query
        .filter_by(assignment_id=assignment_id)
        .order_by(Submission.submitted_at.desc())
        .all()
    )

    return jsonify({
        "submissions": [s.to_dict() for s in submissions],
    }), 200


@assignments_bp.route("/api/assignments/<int:assignment_id>/submit", methods=["POST"])
@jwt_required()
def submit_assignment(assignment_id):
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)

    if not user or user.role != "student":
        return jsonify({"error": "Only students can submit assignments"}), 403

    assignment = Assignment.query.get(assignment_id)
    if not assignment:
        return jsonify({"error": "Assignment not found"}), 404

    # Check enrollment
    enrollment = Enrollment.query.filter_by(
        user_id=user_id, classroom_id=assignment.classroom_id
    ).first()
    if not enrollment:
        return jsonify({"error": "You are not enrolled in this classroom"}), 403

    # Check duplicate
    existing = Submission.query.filter_by(assignment_id=assignment_id, student_id=user_id).first()
    if existing:
        return jsonify({"error": "You have already submitted this assignment"}), 409

    data = request.get_json()
    if not data:
        return jsonify({"error": "Request body is required"}), 400

    content = data.get("content", "").strip()
    if not content:
        return jsonify({"error": "Submission content is required"}), 400

    submission = Submission(
        assignment_id=assignment_id,
        student_id=user_id,
        content=content,
    )
    db.session.add(submission)
    db.session.commit()

    return jsonify({
        "message": "Assignment submitted",
        "submission": submission.to_dict(),
    }), 201


@assignments_bp.route("/api/submissions/<int:submission_id>/grade", methods=["PATCH"])
@jwt_required()
def grade_submission(submission_id):
    user_id = int(get_jwt_identity())
    submission = Submission.query.get(submission_id)

    if not submission:
        return jsonify({"error": "Submission not found"}), 404

    assignment = Assignment.query.get(submission.assignment_id)
    classroom = Classroom.query.get(assignment.classroom_id)

    if not classroom or classroom.teacher_id != user_id:
        return jsonify({"error": "Only the teacher can grade submissions"}), 403

    data = request.get_json()
    if not data:
        return jsonify({"error": "Request body is required"}), 400

    grade = data.get("grade")
    if grade is None or not isinstance(grade, int) or grade < 0 or grade > 100:
        return jsonify({"error": "Grade must be an integer between 0 and 100"}), 400

    submission.grade = grade
    db.session.commit()

    return jsonify({
        "message": "Submission graded",
        "submission": submission.to_dict(),
    }), 200
