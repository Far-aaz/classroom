from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, User, Classroom, Enrollment, Announcement

announcements_bp = Blueprint("announcements", __name__)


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


@announcements_bp.route("/api/classrooms/<int:classroom_id>/announcements", methods=["GET"])
@jwt_required()
def list_announcements(classroom_id):
    user_id = int(get_jwt_identity())
    classroom, _, error = _check_classroom_access(user_id, classroom_id)
    if error:
        return error

    announcements = (
        Announcement.query
        .filter_by(classroom_id=classroom_id)
        .order_by(Announcement.created_at.desc())
        .all()
    )

    return jsonify({
        "announcements": [a.to_dict() for a in announcements],
    }), 200


@announcements_bp.route("/api/classrooms/<int:classroom_id>/announcements", methods=["POST"])
@jwt_required()
def create_announcement(classroom_id):
    user_id = int(get_jwt_identity())
    classroom, is_teacher, error = _check_classroom_access(user_id, classroom_id)
    if error:
        return error

    if not is_teacher:
        return jsonify({"error": "Only the teacher can post announcements"}), 403

    data = request.get_json()
    if not data:
        return jsonify({"error": "Request body is required"}), 400

    title = data.get("title", "").strip()
    content = data.get("content", "").strip()

    if not title or not content:
        return jsonify({"error": "Title and content are required"}), 400

    announcement = Announcement(
        classroom_id=classroom_id,
        author_id=user_id,
        title=title,
        content=content,
    )
    db.session.add(announcement)
    db.session.commit()

    return jsonify({
        "message": "Announcement posted",
        "announcement": announcement.to_dict(),
    }), 201
