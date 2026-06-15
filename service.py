from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_tournament_participants(
    request: Request,
    db: Session,
):

    query = db.query(models.TournamentParticipants)

    tournament_participants_all = query.all()
    tournament_participants_all = (
        [new_data.to_dict() for new_data in tournament_participants_all]
        if tournament_participants_all
        else tournament_participants_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tournament_participants_all": tournament_participants_all},
    }
    return res


async def get_tournament_participants_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TournamentParticipants)
    query = query.filter(and_(models.TournamentParticipants.id == id))

    tournament_participants_one = query.first()

    tournament_participants_one = (
        (
            tournament_participants_one.to_dict()
            if hasattr(tournament_participants_one, "to_dict")
            else vars(tournament_participants_one)
        )
        if tournament_participants_one
        else tournament_participants_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tournament_participants_one": tournament_participants_one},
    }
    return res


async def get_students(
    request: Request,
    db: Session,
):

    query = db.query(models.Students)

    students_all = query.all()
    students_all = (
        [new_data.to_dict() for new_data in students_all]
        if students_all
        else students_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"students_all": students_all},
    }
    return res


async def get_teacher_class_assignments(
    request: Request,
    db: Session,
):

    query = db.query(models.TeacherClassAssignments)

    teacher_class_assignments_all = query.all()
    teacher_class_assignments_all = (
        [new_data.to_dict() for new_data in teacher_class_assignments_all]
        if teacher_class_assignments_all
        else teacher_class_assignments_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"teacher_class_assignments_all": teacher_class_assignments_all},
    }
    return res


async def get_teacher_class_assignments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TeacherClassAssignments)
    query = query.filter(and_(models.TeacherClassAssignments.id == id))

    teacher_class_assignments_one = query.first()

    teacher_class_assignments_one = (
        (
            teacher_class_assignments_one.to_dict()
            if hasattr(teacher_class_assignments_one, "to_dict")
            else vars(teacher_class_assignments_one)
        )
        if teacher_class_assignments_one
        else teacher_class_assignments_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"teacher_class_assignments_one": teacher_class_assignments_one},
    }
    return res


async def post_teacher_class_assignments(
    request: Request,
    db: Session,
    raw_data: schemas.PostTeacherClassAssignments,
):
    teacher_id: Union[int, float] = raw_data.teacher_id
    grade: Union[int, float] = raw_data.grade
    subject_id: Union[int, float] = raw_data.subject_id
    class_section: str = raw_data.class_section
    school_name: str = raw_data.school_name
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "grade": grade,
        "subject_id": subject_id,
        "teacher_id": teacher_id,
        "school_name": school_name,
        "class_section": class_section,
        "created_at_dt": created_at_dt,
    }
    new_teacher_class_assignments = models.TeacherClassAssignments(**record_to_be_added)
    db.add(new_teacher_class_assignments)
    db.commit()
    db.refresh(new_teacher_class_assignments)
    teacher_class_assignments_inserted_record = new_teacher_class_assignments.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "teacher_class_assignments_inserted_record": teacher_class_assignments_inserted_record
        },
    }
    return res


async def post_tournament_participants(
    request: Request,
    db: Session,
    raw_data: schemas.PostTournamentParticipants,
):
    tournament_id: Union[int, float] = raw_data.tournament_id
    student_id: Union[int, float] = raw_data.student_id
    score: Union[int, float] = raw_data.score
    rank: Union[int, float] = raw_data.rank
    joined_at_dt: str = convert_to_datetime(raw_data.joined_at_dt)

    record_to_be_added = {
        "rank": rank,
        "score": score,
        "student_id": student_id,
        "joined_at_dt": joined_at_dt,
        "tournament_id": tournament_id,
    }
    new_tournament_participants = models.TournamentParticipants(**record_to_be_added)
    db.add(new_tournament_participants)
    db.commit()
    db.refresh(new_tournament_participants)
    tournament_participants_inserted_record = new_tournament_participants.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "tournament_participants_inserted_record": tournament_participants_inserted_record
        },
    }
    return res


async def get_daily_challenges(
    request: Request,
    db: Session,
):

    query = db.query(models.DailyChallenges)

    daily_challenges_all = query.all()
    daily_challenges_all = (
        [new_data.to_dict() for new_data in daily_challenges_all]
        if daily_challenges_all
        else daily_challenges_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"daily_challenges_all": daily_challenges_all},
    }
    return res


async def get_avatar_items(
    request: Request,
    db: Session,
):

    query = db.query(models.AvatarItems)

    avatar_items_all = query.all()
    avatar_items_all = (
        [new_data.to_dict() for new_data in avatar_items_all]
        if avatar_items_all
        else avatar_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"avatar_items_all": avatar_items_all},
    }
    return res


async def get_scoreboard(
    request: Request,
    db: Session,
):

    query = db.query(models.Scoreboard)

    scoreboard_all = query.all()
    scoreboard_all = (
        [new_data.to_dict() for new_data in scoreboard_all]
        if scoreboard_all
        else scoreboard_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"scoreboard_all": scoreboard_all},
    }
    return res


async def get_scoreboard_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Scoreboard)
    query = query.filter(and_(models.Scoreboard.id == id))

    scoreboard_one = query.first()

    scoreboard_one = (
        (
            scoreboard_one.to_dict()
            if hasattr(scoreboard_one, "to_dict")
            else vars(scoreboard_one)
        )
        if scoreboard_one
        else scoreboard_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"scoreboard_one": scoreboard_one},
    }
    return res


async def get_teacher_quest_assignments(
    request: Request,
    db: Session,
):

    query = db.query(models.TeacherQuestAssignments)

    teacher_quest_assignments_all = query.all()
    teacher_quest_assignments_all = (
        [new_data.to_dict() for new_data in teacher_quest_assignments_all]
        if teacher_quest_assignments_all
        else teacher_quest_assignments_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"teacher_quest_assignments_all": teacher_quest_assignments_all},
    }
    return res


async def get_teacher_quest_assignments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TeacherQuestAssignments)
    query = query.filter(and_(models.TeacherQuestAssignments.id == id))

    teacher_quest_assignments_one = query.first()

    teacher_quest_assignments_one = (
        (
            teacher_quest_assignments_one.to_dict()
            if hasattr(teacher_quest_assignments_one, "to_dict")
            else vars(teacher_quest_assignments_one)
        )
        if teacher_quest_assignments_one
        else teacher_quest_assignments_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"teacher_quest_assignments_one": teacher_quest_assignments_one},
    }
    return res


async def post_teacher_quest_assignments(
    request: Request,
    db: Session,
    raw_data: schemas.PostTeacherQuestAssignments,
):
    teacher_id: Union[int, float] = raw_data.teacher_id
    quest_id: Union[int, float] = raw_data.quest_id
    assigned_to_grade: Union[int, float] = raw_data.assigned_to_grade
    assigned_to_section: str = raw_data.assigned_to_section
    is_locked: Union[int, float] = raw_data.is_locked
    assigned_at_dt: str = convert_to_datetime(raw_data.assigned_at_dt)

    record_to_be_added = {
        "quest_id": quest_id,
        "is_locked": is_locked,
        "teacher_id": teacher_id,
        "assigned_at_dt": assigned_at_dt,
        "assigned_to_grade": assigned_to_grade,
        "assigned_to_section": assigned_to_section,
    }
    new_teacher_quest_assignments = models.TeacherQuestAssignments(**record_to_be_added)
    db.add(new_teacher_quest_assignments)
    db.commit()
    db.refresh(new_teacher_quest_assignments)
    teacher_quest_assignments_inserted_record = new_teacher_quest_assignments.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "teacher_quest_assignments_inserted_record": teacher_quest_assignments_inserted_record
        },
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_tournaments(
    request: Request,
    db: Session,
):

    query = db.query(models.Tournaments)

    tournaments_all = query.all()
    tournaments_all = (
        [new_data.to_dict() for new_data in tournaments_all]
        if tournaments_all
        else tournaments_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tournaments_all": tournaments_all},
    }
    return res


async def get_student_achievements(
    request: Request,
    db: Session,
):

    query = db.query(models.StudentAchievements)

    student_achievements_all = query.all()
    student_achievements_all = (
        [new_data.to_dict() for new_data in student_achievements_all]
        if student_achievements_all
        else student_achievements_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"student_achievements_all": student_achievements_all},
    }
    return res


async def get_student_achievements_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StudentAchievements)
    query = query.filter(and_(models.StudentAchievements.id == id))

    student_achievements_one = query.first()

    student_achievements_one = (
        (
            student_achievements_one.to_dict()
            if hasattr(student_achievements_one, "to_dict")
            else vars(student_achievements_one)
        )
        if student_achievements_one
        else student_achievements_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"student_achievements_one": student_achievements_one},
    }
    return res


async def get_student_daily_challenge_attempts(
    request: Request,
    db: Session,
):

    query = db.query(models.StudentDailyChallengeAttempts)

    student_daily_challenge_attempts_all = query.all()
    student_daily_challenge_attempts_all = (
        [new_data.to_dict() for new_data in student_daily_challenge_attempts_all]
        if student_daily_challenge_attempts_all
        else student_daily_challenge_attempts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "student_daily_challenge_attempts_all": student_daily_challenge_attempts_all
        },
    }
    return res


async def get_student_avatar_items(
    request: Request,
    db: Session,
):

    query = db.query(models.StudentAvatarItems)

    student_avatar_items_all = query.all()
    student_avatar_items_all = (
        [new_data.to_dict() for new_data in student_avatar_items_all]
        if student_avatar_items_all
        else student_avatar_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"student_avatar_items_all": student_avatar_items_all},
    }
    return res


async def get_student_avatar_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StudentAvatarItems)
    query = query.filter(and_(models.StudentAvatarItems.id == id))

    student_avatar_items_one = query.first()

    student_avatar_items_one = (
        (
            student_avatar_items_one.to_dict()
            if hasattr(student_avatar_items_one, "to_dict")
            else vars(student_avatar_items_one)
        )
        if student_avatar_items_one
        else student_avatar_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"student_avatar_items_one": student_avatar_items_one},
    }
    return res


async def post_student_avatar_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostStudentAvatarItems,
):
    student_id: Union[int, float] = raw_data.student_id
    avatar_item_id: Union[int, float] = raw_data.avatar_item_id
    is_equipped: Union[int, float] = raw_data.is_equipped
    unlocked_at_dt: str = convert_to_datetime(raw_data.unlocked_at_dt)

    record_to_be_added = {
        "student_id": student_id,
        "is_equipped": is_equipped,
        "avatar_item_id": avatar_item_id,
        "unlocked_at_dt": unlocked_at_dt,
    }
    new_student_avatar_items = models.StudentAvatarItems(**record_to_be_added)
    db.add(new_student_avatar_items)
    db.commit()
    db.refresh(new_student_avatar_items)
    student_avatar_items_inserted_record = new_student_avatar_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "student_avatar_items_inserted_record": student_avatar_items_inserted_record
        },
    }
    return res


async def put_student_avatar_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStudentAvatarItemsId,
):
    id: str = raw_data.id
    student_id: Union[int, float] = raw_data.student_id
    avatar_item_id: Union[int, float] = raw_data.avatar_item_id
    is_equipped: Union[int, float] = raw_data.is_equipped
    unlocked_at_dt: str = convert_to_datetime(raw_data.unlocked_at_dt)

    query = db.query(models.StudentAvatarItems)
    query = query.filter(and_(models.StudentAvatarItems.id == id))
    student_avatar_items_edited_record = query.first()

    if student_avatar_items_edited_record:
        for key, value in {
            "id": id,
            "student_id": student_id,
            "is_equipped": is_equipped,
            "avatar_item_id": avatar_item_id,
            "unlocked_at_dt": unlocked_at_dt,
        }.items():
            setattr(student_avatar_items_edited_record, key, value)

        db.commit()

        db.refresh(student_avatar_items_edited_record)

        student_avatar_items_edited_record = (
            student_avatar_items_edited_record.to_dict()
            if hasattr(student_avatar_items_edited_record, "to_dict")
            else vars(student_avatar_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "student_avatar_items_edited_record": student_avatar_items_edited_record
        },
    }
    return res


async def get_achievements(
    request: Request,
    db: Session,
):

    query = db.query(models.Achievements)

    achievements_all = query.all()
    achievements_all = (
        [new_data.to_dict() for new_data in achievements_all]
        if achievements_all
        else achievements_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"achievements_all": achievements_all},
    }
    return res


async def get_achievements_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Achievements)
    query = query.filter(and_(models.Achievements.id == id))

    achievements_one = query.first()

    achievements_one = (
        (
            achievements_one.to_dict()
            if hasattr(achievements_one, "to_dict")
            else vars(achievements_one)
        )
        if achievements_one
        else achievements_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"achievements_one": achievements_one},
    }
    return res


async def post_achievements(
    request: Request,
    db: Session,
    raw_data: schemas.PostAchievements,
):
    name: str = raw_data.name
    description: str = raw_data.description
    badge_icon_url: str = raw_data.badge_icon_url
    xp_threshold: Union[int, float] = raw_data.xp_threshold
    subject_id: Union[int, float] = raw_data.subject_id
    achievement_type: str = raw_data.achievement_type
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "subject_id": subject_id,
        "description": description,
        "xp_threshold": xp_threshold,
        "created_at_dt": created_at_dt,
        "badge_icon_url": badge_icon_url,
        "achievement_type": achievement_type,
    }
    new_achievements = models.Achievements(**record_to_be_added)
    db.add(new_achievements)
    db.commit()
    db.refresh(new_achievements)
    achievements_inserted_record = new_achievements.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"achievements_inserted_record": achievements_inserted_record},
    }
    return res


async def put_achievements_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAchievementsId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    description: str = raw_data.description
    badge_icon_url: str = raw_data.badge_icon_url
    xp_threshold: Union[int, float] = raw_data.xp_threshold
    subject_id: Union[int, float] = raw_data.subject_id
    achievement_type: str = raw_data.achievement_type
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Achievements)
    query = query.filter(and_(models.Achievements.id == id))
    achievements_edited_record = query.first()

    if achievements_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "subject_id": subject_id,
            "description": description,
            "xp_threshold": xp_threshold,
            "created_at_dt": created_at_dt,
            "badge_icon_url": badge_icon_url,
            "achievement_type": achievement_type,
        }.items():
            setattr(achievements_edited_record, key, value)

        db.commit()

        db.refresh(achievements_edited_record)

        achievements_edited_record = (
            achievements_edited_record.to_dict()
            if hasattr(achievements_edited_record, "to_dict")
            else vars(achievements_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"achievements_edited_record": achievements_edited_record},
    }
    return res


async def get_sessions(
    request: Request,
    db: Session,
):

    query = db.query(models.Sessions)

    sessions_all = query.all()
    sessions_all = (
        [new_data.to_dict() for new_data in sessions_all]
        if sessions_all
        else sessions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sessions_all": sessions_all},
    }
    return res


async def get_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Sessions)
    query = query.filter(and_(models.Sessions.id == id))

    sessions_one = query.first()

    sessions_one = (
        (
            sessions_one.to_dict()
            if hasattr(sessions_one, "to_dict")
            else vars(sessions_one)
        )
        if sessions_one
        else sessions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sessions_one": sessions_one},
    }
    return res


async def post_sessions(
    request: Request,
    db: Session,
    raw_data: schemas.PostSessions,
):
    student_id: Union[int, float] = raw_data.student_id
    subject_id: Union[int, float] = raw_data.subject_id
    exit_quiz_score: Union[int, float] = raw_data.exit_quiz_score
    xp_earned: Union[int, float] = raw_data.xp_earned
    questions_attempted: Union[int, float] = raw_data.questions_attempted
    correct_answers: Union[int, float] = raw_data.correct_answers
    streak_bonus_xp: Union[int, float] = raw_data.streak_bonus_xp
    session_start_dt: str = convert_to_datetime(raw_data.session_start_dt)
    session_end_dt: str = convert_to_datetime(raw_data.session_end_dt)

    record_to_be_added = {
        "xp_earned": xp_earned,
        "student_id": student_id,
        "subject_id": subject_id,
        "session_end_dt": session_end_dt,
        "correct_answers": correct_answers,
        "exit_quiz_score": exit_quiz_score,
        "streak_bonus_xp": streak_bonus_xp,
        "session_start_dt": session_start_dt,
        "questions_attempted": questions_attempted,
    }
    new_sessions = models.Sessions(**record_to_be_added)
    db.add(new_sessions)
    db.commit()
    db.refresh(new_sessions)
    sessions_inserted_record = new_sessions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sessions_inserted_record": sessions_inserted_record},
    }
    return res


async def get_duels(
    request: Request,
    db: Session,
):

    query = db.query(models.Duels)

    duels_all = query.all()
    duels_all = (
        [new_data.to_dict() for new_data in duels_all] if duels_all else duels_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"duels_all": duels_all},
    }
    return res


async def get_duels_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Duels)
    query = query.filter(and_(models.Duels.id == id))

    duels_one = query.first()

    duels_one = (
        (duels_one.to_dict() if hasattr(duels_one, "to_dict") else vars(duels_one))
        if duels_one
        else duels_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"duels_one": duels_one},
    }
    return res


async def post_duels(
    request: Request,
    db: Session,
    raw_data: schemas.PostDuels,
):
    challenger_student_id: Union[int, float] = raw_data.challenger_student_id
    opponent_student_id: Union[int, float] = raw_data.opponent_student_id
    subject_id: Union[int, float] = raw_data.subject_id
    status: str = raw_data.status
    challenger_score: Union[int, float] = raw_data.challenger_score
    opponent_score: Union[int, float] = raw_data.opponent_score
    winner_student_id: Union[int, float] = raw_data.winner_student_id
    started_at_dt: str = convert_to_datetime(raw_data.started_at_dt)
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "status": status,
        "subject_id": subject_id,
        "created_at_dt": created_at_dt,
        "started_at_dt": started_at_dt,
        "opponent_score": opponent_score,
        "completed_at_dt": completed_at_dt,
        "challenger_score": challenger_score,
        "winner_student_id": winner_student_id,
        "opponent_student_id": opponent_student_id,
        "challenger_student_id": challenger_student_id,
    }
    new_duels = models.Duels(**record_to_be_added)
    db.add(new_duels)
    db.commit()
    db.refresh(new_duels)
    duels_inserted_record = new_duels.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"duels_inserted_record": duels_inserted_record},
    }
    return res


async def get_session_quests(
    request: Request,
    db: Session,
):

    query = db.query(models.SessionQuests)

    session_quests_all = query.all()
    session_quests_all = (
        [new_data.to_dict() for new_data in session_quests_all]
        if session_quests_all
        else session_quests_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"session_quests_all": session_quests_all},
    }
    return res


async def get_exit_quiz_questions(
    request: Request,
    db: Session,
):

    query = db.query(models.ExitQuizQuestions)

    exit_quiz_questions_all = query.all()
    exit_quiz_questions_all = (
        [new_data.to_dict() for new_data in exit_quiz_questions_all]
        if exit_quiz_questions_all
        else exit_quiz_questions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"exit_quiz_questions_all": exit_quiz_questions_all},
    }
    return res


async def delete_student_avatar_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StudentAvatarItems)
    query = query.filter(and_(models.StudentAvatarItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        student_avatar_items_deleted = record_to_delete.to_dict()
    else:
        student_avatar_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"student_avatar_items_deleted": student_avatar_items_deleted},
    }
    return res


async def get_subjects(
    request: Request,
    db: Session,
):

    query = db.query(models.Subjects)

    subjects_all = query.all()
    subjects_all = (
        [new_data.to_dict() for new_data in subjects_all]
        if subjects_all
        else subjects_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subjects_all": subjects_all},
    }
    return res


async def get_subjects_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Subjects)
    query = query.filter(and_(models.Subjects.id == id))

    subjects_one = query.first()

    subjects_one = (
        (
            subjects_one.to_dict()
            if hasattr(subjects_one, "to_dict")
            else vars(subjects_one)
        )
        if subjects_one
        else subjects_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subjects_one": subjects_one},
    }
    return res


async def post_subjects(
    request: Request,
    db: Session,
    raw_data: schemas.PostSubjects,
):
    name: str = raw_data.name
    grade: Union[int, float] = raw_data.grade
    world_theme: str = raw_data.world_theme
    description: str = raw_data.description
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "grade": grade,
        "description": description,
        "world_theme": world_theme,
        "created_at_dt": created_at_dt,
    }
    new_subjects = models.Subjects(**record_to_be_added)
    db.add(new_subjects)
    db.commit()
    db.refresh(new_subjects)
    subjects_inserted_record = new_subjects.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subjects_inserted_record": subjects_inserted_record},
    }
    return res


async def put_subjects_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSubjectsId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    grade: Union[int, float] = raw_data.grade
    world_theme: str = raw_data.world_theme
    description: str = raw_data.description
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Subjects)
    query = query.filter(and_(models.Subjects.id == id))
    subjects_edited_record = query.first()

    if subjects_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "grade": grade,
            "description": description,
            "world_theme": world_theme,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(subjects_edited_record, key, value)

        db.commit()

        db.refresh(subjects_edited_record)

        subjects_edited_record = (
            subjects_edited_record.to_dict()
            if hasattr(subjects_edited_record, "to_dict")
            else vars(subjects_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subjects_edited_record": subjects_edited_record},
    }
    return res


async def get_session_quests_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SessionQuests)
    query = query.filter(and_(models.SessionQuests.id == id))

    session_quests_one = query.first()

    session_quests_one = (
        (
            session_quests_one.to_dict()
            if hasattr(session_quests_one, "to_dict")
            else vars(session_quests_one)
        )
        if session_quests_one
        else session_quests_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"session_quests_one": session_quests_one},
    }
    return res


async def post_session_quests(
    request: Request,
    db: Session,
    raw_data: schemas.PostSessionQuests,
):
    session_id: Union[int, float] = raw_data.session_id
    quest_id: Union[int, float] = raw_data.quest_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "quest_id": quest_id,
        "session_id": session_id,
        "created_at_dt": created_at_dt,
    }
    new_session_quests = models.SessionQuests(**record_to_be_added)
    db.add(new_session_quests)
    db.commit()
    db.refresh(new_session_quests)
    session_quests_inserted_record = new_session_quests.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"session_quests_inserted_record": session_quests_inserted_record},
    }
    return res


async def put_session_quests_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSessionQuestsId,
):
    id: str = raw_data.id
    session_id: Union[int, float] = raw_data.session_id
    quest_id: Union[int, float] = raw_data.quest_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.SessionQuests)
    query = query.filter(and_(models.SessionQuests.id == id))
    session_quests_edited_record = query.first()

    if session_quests_edited_record:
        for key, value in {
            "id": id,
            "quest_id": quest_id,
            "session_id": session_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(session_quests_edited_record, key, value)

        db.commit()

        db.refresh(session_quests_edited_record)

        session_quests_edited_record = (
            session_quests_edited_record.to_dict()
            if hasattr(session_quests_edited_record, "to_dict")
            else vars(session_quests_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"session_quests_edited_record": session_quests_edited_record},
    }
    return res


async def delete_session_quests_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SessionQuests)
    query = query.filter(and_(models.SessionQuests.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        session_quests_deleted = record_to_delete.to_dict()
    else:
        session_quests_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"session_quests_deleted": session_quests_deleted},
    }
    return res


async def get_exit_quiz_questions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ExitQuizQuestions)
    query = query.filter(and_(models.ExitQuizQuestions.id == id))

    exit_quiz_questions_one = query.first()

    exit_quiz_questions_one = (
        (
            exit_quiz_questions_one.to_dict()
            if hasattr(exit_quiz_questions_one, "to_dict")
            else vars(exit_quiz_questions_one)
        )
        if exit_quiz_questions_one
        else exit_quiz_questions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"exit_quiz_questions_one": exit_quiz_questions_one},
    }
    return res


async def post_exit_quiz_questions(
    request: Request,
    db: Session,
    raw_data: schemas.PostExitQuizQuestions,
):
    session_id: Union[int, float] = raw_data.session_id
    quest_id: Union[int, float] = raw_data.quest_id
    question_text: str = raw_data.question_text
    options: str = raw_data.options
    correct_option_index: Union[int, float] = raw_data.correct_option_index
    student_answer_index: Union[int, float] = raw_data.student_answer_index
    is_correct: Union[int, float] = raw_data.is_correct
    time_taken_seconds: Union[int, float] = raw_data.time_taken_seconds
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "options": options,
        "quest_id": quest_id,
        "is_correct": is_correct,
        "session_id": session_id,
        "created_at_dt": created_at_dt,
        "question_text": question_text,
        "time_taken_seconds": time_taken_seconds,
        "correct_option_index": correct_option_index,
        "student_answer_index": student_answer_index,
    }
    new_exit_quiz_questions = models.ExitQuizQuestions(**record_to_be_added)
    db.add(new_exit_quiz_questions)
    db.commit()
    db.refresh(new_exit_quiz_questions)
    exit_quiz_questions_inserted_record = new_exit_quiz_questions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "exit_quiz_questions_inserted_record": exit_quiz_questions_inserted_record
        },
    }
    return res


async def put_exit_quiz_questions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutExitQuizQuestionsId,
):
    id: str = raw_data.id
    session_id: Union[int, float] = raw_data.session_id
    quest_id: Union[int, float] = raw_data.quest_id
    question_text: str = raw_data.question_text
    options: str = raw_data.options
    correct_option_index: Union[int, float] = raw_data.correct_option_index
    student_answer_index: Union[int, float] = raw_data.student_answer_index
    is_correct: Union[int, float] = raw_data.is_correct
    time_taken_seconds: Union[int, float] = raw_data.time_taken_seconds
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ExitQuizQuestions)
    query = query.filter(and_(models.ExitQuizQuestions.id == id))
    exit_quiz_questions_edited_record = query.first()

    if exit_quiz_questions_edited_record:
        for key, value in {
            "id": id,
            "options": options,
            "quest_id": quest_id,
            "is_correct": is_correct,
            "session_id": session_id,
            "created_at_dt": created_at_dt,
            "question_text": question_text,
            "time_taken_seconds": time_taken_seconds,
            "correct_option_index": correct_option_index,
            "student_answer_index": student_answer_index,
        }.items():
            setattr(exit_quiz_questions_edited_record, key, value)

        db.commit()

        db.refresh(exit_quiz_questions_edited_record)

        exit_quiz_questions_edited_record = (
            exit_quiz_questions_edited_record.to_dict()
            if hasattr(exit_quiz_questions_edited_record, "to_dict")
            else vars(exit_quiz_questions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "exit_quiz_questions_edited_record": exit_quiz_questions_edited_record
        },
    }
    return res


async def delete_exit_quiz_questions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ExitQuizQuestions)
    query = query.filter(and_(models.ExitQuizQuestions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        exit_quiz_questions_deleted = record_to_delete.to_dict()
    else:
        exit_quiz_questions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"exit_quiz_questions_deleted": exit_quiz_questions_deleted},
    }
    return res


async def put_sessions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSessionsId,
):
    id: str = raw_data.id
    student_id: Union[int, float] = raw_data.student_id
    subject_id: Union[int, float] = raw_data.subject_id
    exit_quiz_score: Union[int, float] = raw_data.exit_quiz_score
    xp_earned: Union[int, float] = raw_data.xp_earned
    questions_attempted: Union[int, float] = raw_data.questions_attempted
    correct_answers: Union[int, float] = raw_data.correct_answers
    streak_bonus_xp: Union[int, float] = raw_data.streak_bonus_xp
    session_start_dt: str = convert_to_datetime(raw_data.session_start_dt)
    session_end_dt: str = convert_to_datetime(raw_data.session_end_dt)

    query = db.query(models.Sessions)
    query = query.filter(and_(models.Sessions.id == id))
    sessions_edited_record = query.first()

    if sessions_edited_record:
        for key, value in {
            "id": id,
            "xp_earned": xp_earned,
            "student_id": student_id,
            "subject_id": subject_id,
            "session_end_dt": session_end_dt,
            "correct_answers": correct_answers,
            "exit_quiz_score": exit_quiz_score,
            "streak_bonus_xp": streak_bonus_xp,
            "session_start_dt": session_start_dt,
            "questions_attempted": questions_attempted,
        }.items():
            setattr(sessions_edited_record, key, value)

        db.commit()

        db.refresh(sessions_edited_record)

        sessions_edited_record = (
            sessions_edited_record.to_dict()
            if hasattr(sessions_edited_record, "to_dict")
            else vars(sessions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sessions_edited_record": sessions_edited_record},
    }
    return res


async def delete_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Sessions)
    query = query.filter(and_(models.Sessions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        sessions_deleted = record_to_delete.to_dict()
    else:
        sessions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sessions_deleted": sessions_deleted},
    }
    return res


async def get_teachers(
    request: Request,
    db: Session,
):

    query = db.query(models.Teachers)

    teachers_all = query.all()
    teachers_all = (
        [new_data.to_dict() for new_data in teachers_all]
        if teachers_all
        else teachers_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"teachers_all": teachers_all},
    }
    return res


async def get_teachers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Teachers)
    query = query.filter(and_(models.Teachers.id == id))

    teachers_one = query.first()

    teachers_one = (
        (
            teachers_one.to_dict()
            if hasattr(teachers_one, "to_dict")
            else vars(teachers_one)
        )
        if teachers_one
        else teachers_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"teachers_one": teachers_one},
    }
    return res


async def put_teacher_quest_assignments_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTeacherQuestAssignmentsId,
):
    id: str = raw_data.id
    teacher_id: Union[int, float] = raw_data.teacher_id
    quest_id: Union[int, float] = raw_data.quest_id
    assigned_to_grade: Union[int, float] = raw_data.assigned_to_grade
    assigned_to_section: str = raw_data.assigned_to_section
    is_locked: Union[int, float] = raw_data.is_locked
    assigned_at_dt: str = convert_to_datetime(raw_data.assigned_at_dt)

    query = db.query(models.TeacherQuestAssignments)
    query = query.filter(and_(models.TeacherQuestAssignments.id == id))
    teacher_quest_assignments_edited_record = query.first()

    if teacher_quest_assignments_edited_record:
        for key, value in {
            "id": id,
            "quest_id": quest_id,
            "is_locked": is_locked,
            "teacher_id": teacher_id,
            "assigned_at_dt": assigned_at_dt,
            "assigned_to_grade": assigned_to_grade,
            "assigned_to_section": assigned_to_section,
        }.items():
            setattr(teacher_quest_assignments_edited_record, key, value)

        db.commit()

        db.refresh(teacher_quest_assignments_edited_record)

        teacher_quest_assignments_edited_record = (
            teacher_quest_assignments_edited_record.to_dict()
            if hasattr(teacher_quest_assignments_edited_record, "to_dict")
            else vars(teacher_quest_assignments_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "teacher_quest_assignments_edited_record": teacher_quest_assignments_edited_record
        },
    }
    return res


async def get_tournaments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Tournaments)
    query = query.filter(and_(models.Tournaments.id == id))

    tournaments_one = query.first()

    tournaments_one = (
        (
            tournaments_one.to_dict()
            if hasattr(tournaments_one, "to_dict")
            else vars(tournaments_one)
        )
        if tournaments_one
        else tournaments_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tournaments_one": tournaments_one},
    }
    return res


async def post_tournaments(
    request: Request,
    db: Session,
    raw_data: schemas.PostTournaments,
):
    title: str = raw_data.title
    subject_id: Union[int, float] = raw_data.subject_id
    start_dt: str = convert_to_datetime(raw_data.start_dt)
    end_dt: str = convert_to_datetime(raw_data.end_dt)
    xp_reward_first: Union[int, float] = raw_data.xp_reward_first
    xp_reward_second: Union[int, float] = raw_data.xp_reward_second
    xp_reward_third: Union[int, float] = raw_data.xp_reward_third
    avatar_reward_item_id: Union[int, float] = raw_data.avatar_reward_item_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "title": title,
        "end_dt": end_dt,
        "start_dt": start_dt,
        "subject_id": subject_id,
        "created_at_dt": created_at_dt,
        "xp_reward_first": xp_reward_first,
        "xp_reward_third": xp_reward_third,
        "xp_reward_second": xp_reward_second,
        "avatar_reward_item_id": avatar_reward_item_id,
    }
    new_tournaments = models.Tournaments(**record_to_be_added)
    db.add(new_tournaments)
    db.commit()
    db.refresh(new_tournaments)
    tournaments_inserted_record = new_tournaments.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tournaments_inserted_record": tournaments_inserted_record},
    }
    return res


async def put_tournaments_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTournamentsId,
):
    id: str = raw_data.id
    title: str = raw_data.title
    subject_id: Union[int, float] = raw_data.subject_id
    start_dt: str = convert_to_datetime(raw_data.start_dt)
    end_dt: str = convert_to_datetime(raw_data.end_dt)
    xp_reward_first: Union[int, float] = raw_data.xp_reward_first
    xp_reward_second: Union[int, float] = raw_data.xp_reward_second
    xp_reward_third: Union[int, float] = raw_data.xp_reward_third
    avatar_reward_item_id: Union[int, float] = raw_data.avatar_reward_item_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Tournaments)
    query = query.filter(and_(models.Tournaments.id == id))
    tournaments_edited_record = query.first()

    if tournaments_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "end_dt": end_dt,
            "start_dt": start_dt,
            "subject_id": subject_id,
            "created_at_dt": created_at_dt,
            "xp_reward_first": xp_reward_first,
            "xp_reward_third": xp_reward_third,
            "xp_reward_second": xp_reward_second,
            "avatar_reward_item_id": avatar_reward_item_id,
        }.items():
            setattr(tournaments_edited_record, key, value)

        db.commit()

        db.refresh(tournaments_edited_record)

        tournaments_edited_record = (
            tournaments_edited_record.to_dict()
            if hasattr(tournaments_edited_record, "to_dict")
            else vars(tournaments_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tournaments_edited_record": tournaments_edited_record},
    }
    return res


async def delete_tournaments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Tournaments)
    query = query.filter(and_(models.Tournaments.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        tournaments_deleted = record_to_delete.to_dict()
    else:
        tournaments_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tournaments_deleted": tournaments_deleted},
    }
    return res


async def get_avatar_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AvatarItems)
    query = query.filter(and_(models.AvatarItems.id == id))

    avatar_items_one = query.first()

    avatar_items_one = (
        (
            avatar_items_one.to_dict()
            if hasattr(avatar_items_one, "to_dict")
            else vars(avatar_items_one)
        )
        if avatar_items_one
        else avatar_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"avatar_items_one": avatar_items_one},
    }
    return res


async def post_avatar_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostAvatarItems,
):
    name: str = raw_data.name
    item_type: str = raw_data.item_type
    rarity: str = raw_data.rarity
    unlock_xp_threshold: Union[int, float] = raw_data.unlock_xp_threshold
    image_url: str = raw_data.image_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "rarity": rarity,
        "image_url": image_url,
        "item_type": item_type,
        "created_at_dt": created_at_dt,
        "unlock_xp_threshold": unlock_xp_threshold,
    }
    new_avatar_items = models.AvatarItems(**record_to_be_added)
    db.add(new_avatar_items)
    db.commit()
    db.refresh(new_avatar_items)
    avatar_items_inserted_record = new_avatar_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"avatar_items_inserted_record": avatar_items_inserted_record},
    }
    return res


async def put_avatar_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAvatarItemsId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    item_type: str = raw_data.item_type
    rarity: str = raw_data.rarity
    unlock_xp_threshold: Union[int, float] = raw_data.unlock_xp_threshold
    image_url: str = raw_data.image_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.AvatarItems)
    query = query.filter(and_(models.AvatarItems.id == id))
    avatar_items_edited_record = query.first()

    if avatar_items_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "rarity": rarity,
            "image_url": image_url,
            "item_type": item_type,
            "created_at_dt": created_at_dt,
            "unlock_xp_threshold": unlock_xp_threshold,
        }.items():
            setattr(avatar_items_edited_record, key, value)

        db.commit()

        db.refresh(avatar_items_edited_record)

        avatar_items_edited_record = (
            avatar_items_edited_record.to_dict()
            if hasattr(avatar_items_edited_record, "to_dict")
            else vars(avatar_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"avatar_items_edited_record": avatar_items_edited_record},
    }
    return res


async def delete_avatar_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AvatarItems)
    query = query.filter(and_(models.AvatarItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        avatar_items_deleted = record_to_delete.to_dict()
    else:
        avatar_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"avatar_items_deleted": avatar_items_deleted},
    }
    return res


async def delete_achievements_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Achievements)
    query = query.filter(and_(models.Achievements.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        achievements_deleted = record_to_delete.to_dict()
    else:
        achievements_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"achievements_deleted": achievements_deleted},
    }
    return res


async def delete_subjects_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Subjects)
    query = query.filter(and_(models.Subjects.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        subjects_deleted = record_to_delete.to_dict()
    else:
        subjects_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subjects_deleted": subjects_deleted},
    }
    return res


async def post_scoreboard(
    request: Request,
    db: Session,
    raw_data: schemas.PostScoreboard,
):
    student_id: Union[int, float] = raw_data.student_id
    total_xp: Union[int, float] = raw_data.total_xp
    weekly_xp: Union[int, float] = raw_data.weekly_xp
    global_rank: Union[int, float] = raw_data.global_rank
    class_rank: Union[int, float] = raw_data.class_rank
    school_rank: Union[int, float] = raw_data.school_rank
    last_updated_dt: str = convert_to_datetime(raw_data.last_updated_dt)

    record_to_be_added = {
        "total_xp": total_xp,
        "weekly_xp": weekly_xp,
        "class_rank": class_rank,
        "student_id": student_id,
        "global_rank": global_rank,
        "school_rank": school_rank,
        "last_updated_dt": last_updated_dt,
    }
    new_scoreboard = models.Scoreboard(**record_to_be_added)
    db.add(new_scoreboard)
    db.commit()
    db.refresh(new_scoreboard)
    scoreboard_inserted_record = new_scoreboard.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"scoreboard_inserted_record": scoreboard_inserted_record},
    }
    return res


async def put_scoreboard_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutScoreboardId,
):
    id: str = raw_data.id
    student_id: Union[int, float] = raw_data.student_id
    total_xp: Union[int, float] = raw_data.total_xp
    weekly_xp: Union[int, float] = raw_data.weekly_xp
    global_rank: Union[int, float] = raw_data.global_rank
    class_rank: Union[int, float] = raw_data.class_rank
    school_rank: Union[int, float] = raw_data.school_rank
    last_updated_dt: str = convert_to_datetime(raw_data.last_updated_dt)

    query = db.query(models.Scoreboard)
    query = query.filter(and_(models.Scoreboard.id == id))
    scoreboard_edited_record = query.first()

    if scoreboard_edited_record:
        for key, value in {
            "id": id,
            "total_xp": total_xp,
            "weekly_xp": weekly_xp,
            "class_rank": class_rank,
            "student_id": student_id,
            "global_rank": global_rank,
            "school_rank": school_rank,
            "last_updated_dt": last_updated_dt,
        }.items():
            setattr(scoreboard_edited_record, key, value)

        db.commit()

        db.refresh(scoreboard_edited_record)

        scoreboard_edited_record = (
            scoreboard_edited_record.to_dict()
            if hasattr(scoreboard_edited_record, "to_dict")
            else vars(scoreboard_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"scoreboard_edited_record": scoreboard_edited_record},
    }
    return res


async def delete_scoreboard_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Scoreboard)
    query = query.filter(and_(models.Scoreboard.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        scoreboard_deleted = record_to_delete.to_dict()
    else:
        scoreboard_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"scoreboard_deleted": scoreboard_deleted},
    }
    return res


async def get_quests(
    request: Request,
    db: Session,
):

    query = db.query(models.Quests)

    quests_all = query.all()
    quests_all = (
        [new_data.to_dict() for new_data in quests_all] if quests_all else quests_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quests_all": quests_all},
    }
    return res


async def get_quests_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Quests)
    query = query.filter(and_(models.Quests.id == id))

    quests_one = query.first()

    quests_one = (
        (quests_one.to_dict() if hasattr(quests_one, "to_dict") else vars(quests_one))
        if quests_one
        else quests_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quests_one": quests_one},
    }
    return res


async def post_quests(
    request: Request,
    db: Session,
    raw_data: schemas.PostQuests,
):
    subject_id: Union[int, float] = raw_data.subject_id
    title: str = raw_data.title
    difficulty_tier: str = raw_data.difficulty_tier
    content_blocks: str = raw_data.content_blocks
    xp_reward: Union[int, float] = raw_data.xp_reward
    order_index: Union[int, float] = raw_data.order_index
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "title": title,
        "xp_reward": xp_reward,
        "subject_id": subject_id,
        "order_index": order_index,
        "created_at_dt": created_at_dt,
        "content_blocks": content_blocks,
        "difficulty_tier": difficulty_tier,
    }
    new_quests = models.Quests(**record_to_be_added)
    db.add(new_quests)
    db.commit()
    db.refresh(new_quests)
    quests_inserted_record = new_quests.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quests_inserted_record": quests_inserted_record},
    }
    return res


async def put_quests_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutQuestsId,
):
    id: str = raw_data.id
    subject_id: Union[int, float] = raw_data.subject_id
    title: str = raw_data.title
    difficulty_tier: str = raw_data.difficulty_tier
    content_blocks: str = raw_data.content_blocks
    xp_reward: Union[int, float] = raw_data.xp_reward
    order_index: Union[int, float] = raw_data.order_index
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Quests)
    query = query.filter(and_(models.Quests.id == id))
    quests_edited_record = query.first()

    if quests_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "xp_reward": xp_reward,
            "subject_id": subject_id,
            "order_index": order_index,
            "created_at_dt": created_at_dt,
            "content_blocks": content_blocks,
            "difficulty_tier": difficulty_tier,
        }.items():
            setattr(quests_edited_record, key, value)

        db.commit()

        db.refresh(quests_edited_record)

        quests_edited_record = (
            quests_edited_record.to_dict()
            if hasattr(quests_edited_record, "to_dict")
            else vars(quests_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quests_edited_record": quests_edited_record},
    }
    return res


async def delete_quests_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Quests)
    query = query.filter(and_(models.Quests.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        quests_deleted = record_to_delete.to_dict()
    else:
        quests_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quests_deleted": quests_deleted},
    }
    return res


async def get_student_quest_progress(
    request: Request,
    db: Session,
):

    query = db.query(models.StudentQuestProgress)

    student_quest_progress_all = query.all()
    student_quest_progress_all = (
        [new_data.to_dict() for new_data in student_quest_progress_all]
        if student_quest_progress_all
        else student_quest_progress_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"student_quest_progress_all": student_quest_progress_all},
    }
    return res


async def get_student_quest_progress_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StudentQuestProgress)
    query = query.filter(and_(models.StudentQuestProgress.id == id))

    student_quest_progress_one = query.first()

    student_quest_progress_one = (
        (
            student_quest_progress_one.to_dict()
            if hasattr(student_quest_progress_one, "to_dict")
            else vars(student_quest_progress_one)
        )
        if student_quest_progress_one
        else student_quest_progress_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"student_quest_progress_one": student_quest_progress_one},
    }
    return res


async def post_student_quest_progress(
    request: Request,
    db: Session,
    raw_data: schemas.PostStudentQuestProgress,
):
    student_id: Union[int, float] = raw_data.student_id
    quest_id: Union[int, float] = raw_data.quest_id
    is_completed: Union[int, float] = raw_data.is_completed
    xp_earned: Union[int, float] = raw_data.xp_earned
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "quest_id": quest_id,
        "xp_earned": xp_earned,
        "student_id": student_id,
        "is_completed": is_completed,
        "created_at_dt": created_at_dt,
        "completed_at_dt": completed_at_dt,
    }
    new_student_quest_progress = models.StudentQuestProgress(**record_to_be_added)
    db.add(new_student_quest_progress)
    db.commit()
    db.refresh(new_student_quest_progress)
    student_quest_progress_inserted_record = new_student_quest_progress.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "student_quest_progress_inserted_record": student_quest_progress_inserted_record
        },
    }
    return res


async def put_student_quest_progress_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStudentQuestProgressId,
):
    id: str = raw_data.id
    student_id: Union[int, float] = raw_data.student_id
    quest_id: Union[int, float] = raw_data.quest_id
    is_completed: Union[int, float] = raw_data.is_completed
    xp_earned: Union[int, float] = raw_data.xp_earned
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.StudentQuestProgress)
    query = query.filter(and_(models.StudentQuestProgress.id == id))
    student_quest_progress_edited_record = query.first()

    if student_quest_progress_edited_record:
        for key, value in {
            "id": id,
            "quest_id": quest_id,
            "xp_earned": xp_earned,
            "student_id": student_id,
            "is_completed": is_completed,
            "created_at_dt": created_at_dt,
            "completed_at_dt": completed_at_dt,
        }.items():
            setattr(student_quest_progress_edited_record, key, value)

        db.commit()

        db.refresh(student_quest_progress_edited_record)

        student_quest_progress_edited_record = (
            student_quest_progress_edited_record.to_dict()
            if hasattr(student_quest_progress_edited_record, "to_dict")
            else vars(student_quest_progress_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "student_quest_progress_edited_record": student_quest_progress_edited_record
        },
    }
    return res


async def get_students_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Students)
    query = query.filter(and_(models.Students.id == id))

    students_one = query.first()

    students_one = (
        (
            students_one.to_dict()
            if hasattr(students_one, "to_dict")
            else vars(students_one)
        )
        if students_one
        else students_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"students_one": students_one},
    }
    return res


async def post_student_achievements(
    request: Request,
    db: Session,
    raw_data: schemas.PostStudentAchievements,
):
    student_id: Union[int, float] = raw_data.student_id
    achievement_id: Union[int, float] = raw_data.achievement_id
    earned_at_dt: str = convert_to_datetime(raw_data.earned_at_dt)

    record_to_be_added = {
        "student_id": student_id,
        "earned_at_dt": earned_at_dt,
        "achievement_id": achievement_id,
    }
    new_student_achievements = models.StudentAchievements(**record_to_be_added)
    db.add(new_student_achievements)
    db.commit()
    db.refresh(new_student_achievements)
    student_achievements_inserted_record = new_student_achievements.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "student_achievements_inserted_record": student_achievements_inserted_record
        },
    }
    return res


async def put_student_achievements_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStudentAchievementsId,
):
    id: str = raw_data.id
    student_id: Union[int, float] = raw_data.student_id
    achievement_id: Union[int, float] = raw_data.achievement_id
    earned_at_dt: str = convert_to_datetime(raw_data.earned_at_dt)

    query = db.query(models.StudentAchievements)
    query = query.filter(and_(models.StudentAchievements.id == id))
    student_achievements_edited_record = query.first()

    if student_achievements_edited_record:
        for key, value in {
            "id": id,
            "student_id": student_id,
            "earned_at_dt": earned_at_dt,
            "achievement_id": achievement_id,
        }.items():
            setattr(student_achievements_edited_record, key, value)

        db.commit()

        db.refresh(student_achievements_edited_record)

        student_achievements_edited_record = (
            student_achievements_edited_record.to_dict()
            if hasattr(student_achievements_edited_record, "to_dict")
            else vars(student_achievements_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "student_achievements_edited_record": student_achievements_edited_record
        },
    }
    return res


async def delete_student_achievements_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StudentAchievements)
    query = query.filter(and_(models.StudentAchievements.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        student_achievements_deleted = record_to_delete.to_dict()
    else:
        student_achievements_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"student_achievements_deleted": student_achievements_deleted},
    }
    return res


async def post_teachers(
    request: Request,
    db: Session,
    raw_data: schemas.PostTeachers,
):
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    school_name: str = raw_data.school_name
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "user_id": user_id,
        "school_name": school_name,
        "created_at_dt": created_at_dt,
    }
    new_teachers = models.Teachers(**record_to_be_added)
    db.add(new_teachers)
    db.commit()
    db.refresh(new_teachers)
    teachers_inserted_record = new_teachers.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"teachers_inserted_record": teachers_inserted_record},
    }
    return res


async def put_teachers_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTeachersId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    school_name: str = raw_data.school_name
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Teachers)
    query = query.filter(and_(models.Teachers.id == id))
    teachers_edited_record = query.first()

    if teachers_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "user_id": user_id,
            "school_name": school_name,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(teachers_edited_record, key, value)

        db.commit()

        db.refresh(teachers_edited_record)

        teachers_edited_record = (
            teachers_edited_record.to_dict()
            if hasattr(teachers_edited_record, "to_dict")
            else vars(teachers_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"teachers_edited_record": teachers_edited_record},
    }
    return res


async def delete_teachers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Teachers)
    query = query.filter(and_(models.Teachers.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        teachers_deleted = record_to_delete.to_dict()
    else:
        teachers_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"teachers_deleted": teachers_deleted},
    }
    return res


async def get_xp_history(
    request: Request,
    db: Session,
):

    query = db.query(models.XpHistory)

    xp_history_all = query.all()
    xp_history_all = (
        [new_data.to_dict() for new_data in xp_history_all]
        if xp_history_all
        else xp_history_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"xp_history_all": xp_history_all},
    }
    return res


async def get_student_daily_challenge_attempts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StudentDailyChallengeAttempts)
    query = query.filter(and_(models.StudentDailyChallengeAttempts.id == id))

    student_daily_challenge_attempts_one = query.first()

    student_daily_challenge_attempts_one = (
        (
            student_daily_challenge_attempts_one.to_dict()
            if hasattr(student_daily_challenge_attempts_one, "to_dict")
            else vars(student_daily_challenge_attempts_one)
        )
        if student_daily_challenge_attempts_one
        else student_daily_challenge_attempts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "student_daily_challenge_attempts_one": student_daily_challenge_attempts_one
        },
    }
    return res


async def post_student_daily_challenge_attempts(
    request: Request,
    db: Session,
    raw_data: schemas.PostStudentDailyChallengeAttempts,
):
    student_id: Union[int, float] = raw_data.student_id
    daily_challenge_id: Union[int, float] = raw_data.daily_challenge_id
    score: Union[int, float] = raw_data.score
    xp_earned: Union[int, float] = raw_data.xp_earned
    is_completed: Union[int, float] = raw_data.is_completed
    attempted_at_dt: str = convert_to_datetime(raw_data.attempted_at_dt)

    record_to_be_added = {
        "score": score,
        "xp_earned": xp_earned,
        "student_id": student_id,
        "is_completed": is_completed,
        "attempted_at_dt": attempted_at_dt,
        "daily_challenge_id": daily_challenge_id,
    }
    new_student_daily_challenge_attempts = models.StudentDailyChallengeAttempts(
        **record_to_be_added
    )
    db.add(new_student_daily_challenge_attempts)
    db.commit()
    db.refresh(new_student_daily_challenge_attempts)
    student_daily_challenge_attempts_inserted_record = (
        new_student_daily_challenge_attempts.to_dict()
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "student_daily_challenge_attempts_inserted_record": student_daily_challenge_attempts_inserted_record
        },
    }
    return res


async def put_student_daily_challenge_attempts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStudentDailyChallengeAttemptsId,
):
    id: str = raw_data.id
    student_id: Union[int, float] = raw_data.student_id
    daily_challenge_id: Union[int, float] = raw_data.daily_challenge_id
    score: Union[int, float] = raw_data.score
    xp_earned: Union[int, float] = raw_data.xp_earned
    is_completed: Union[int, float] = raw_data.is_completed
    attempted_at_dt: str = convert_to_datetime(raw_data.attempted_at_dt)

    query = db.query(models.StudentDailyChallengeAttempts)
    query = query.filter(and_(models.StudentDailyChallengeAttempts.id == id))
    student_daily_challenge_attempts_edited_record = query.first()

    if student_daily_challenge_attempts_edited_record:
        for key, value in {
            "id": id,
            "score": score,
            "xp_earned": xp_earned,
            "student_id": student_id,
            "is_completed": is_completed,
            "attempted_at_dt": attempted_at_dt,
            "daily_challenge_id": daily_challenge_id,
        }.items():
            setattr(student_daily_challenge_attempts_edited_record, key, value)

        db.commit()

        db.refresh(student_daily_challenge_attempts_edited_record)

        student_daily_challenge_attempts_edited_record = (
            student_daily_challenge_attempts_edited_record.to_dict()
            if hasattr(student_daily_challenge_attempts_edited_record, "to_dict")
            else vars(student_daily_challenge_attempts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "student_daily_challenge_attempts_edited_record": student_daily_challenge_attempts_edited_record
        },
    }
    return res


async def delete_student_daily_challenge_attempts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StudentDailyChallengeAttempts)
    query = query.filter(and_(models.StudentDailyChallengeAttempts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        student_daily_challenge_attempts_deleted = record_to_delete.to_dict()
    else:
        student_daily_challenge_attempts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "student_daily_challenge_attempts_deleted": student_daily_challenge_attempts_deleted
        },
    }
    return res


async def delete_teacher_quest_assignments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TeacherQuestAssignments)
    query = query.filter(and_(models.TeacherQuestAssignments.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        teacher_quest_assignments_deleted = record_to_delete.to_dict()
    else:
        teacher_quest_assignments_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "teacher_quest_assignments_deleted": teacher_quest_assignments_deleted
        },
    }
    return res


async def get_daily_challenges_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DailyChallenges)
    query = query.filter(and_(models.DailyChallenges.id == id))

    daily_challenges_one = query.first()

    daily_challenges_one = (
        (
            daily_challenges_one.to_dict()
            if hasattr(daily_challenges_one, "to_dict")
            else vars(daily_challenges_one)
        )
        if daily_challenges_one
        else daily_challenges_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"daily_challenges_one": daily_challenges_one},
    }
    return res


async def post_daily_challenges(
    request: Request,
    db: Session,
    raw_data: schemas.PostDailyChallenges,
):
    title: str = raw_data.title
    description: str = raw_data.description
    subject_id: Union[int, float] = raw_data.subject_id
    xp_reward: Union[int, float] = raw_data.xp_reward
    challenge_date: str = convert_to_datetime(raw_data.challenge_date)
    content_blocks: str = raw_data.content_blocks
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "title": title,
        "xp_reward": xp_reward,
        "subject_id": subject_id,
        "description": description,
        "created_at_dt": created_at_dt,
        "challenge_date": challenge_date,
        "content_blocks": content_blocks,
    }
    new_daily_challenges = models.DailyChallenges(**record_to_be_added)
    db.add(new_daily_challenges)
    db.commit()
    db.refresh(new_daily_challenges)
    daily_challenges_inserted_record = new_daily_challenges.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"daily_challenges_inserted_record": daily_challenges_inserted_record},
    }
    return res


async def put_daily_challenges_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDailyChallengesId,
):
    id: str = raw_data.id
    title: str = raw_data.title
    description: str = raw_data.description
    subject_id: Union[int, float] = raw_data.subject_id
    xp_reward: Union[int, float] = raw_data.xp_reward
    challenge_date: str = convert_to_datetime(raw_data.challenge_date)
    content_blocks: str = raw_data.content_blocks
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.DailyChallenges)
    query = query.filter(and_(models.DailyChallenges.id == id))
    daily_challenges_edited_record = query.first()

    if daily_challenges_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "xp_reward": xp_reward,
            "subject_id": subject_id,
            "description": description,
            "created_at_dt": created_at_dt,
            "challenge_date": challenge_date,
            "content_blocks": content_blocks,
        }.items():
            setattr(daily_challenges_edited_record, key, value)

        db.commit()

        db.refresh(daily_challenges_edited_record)

        daily_challenges_edited_record = (
            daily_challenges_edited_record.to_dict()
            if hasattr(daily_challenges_edited_record, "to_dict")
            else vars(daily_challenges_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"daily_challenges_edited_record": daily_challenges_edited_record},
    }
    return res


async def delete_daily_challenges_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DailyChallenges)
    query = query.filter(and_(models.DailyChallenges.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        daily_challenges_deleted = record_to_delete.to_dict()
    else:
        daily_challenges_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"daily_challenges_deleted": daily_challenges_deleted},
    }
    return res


async def delete_student_quest_progress_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StudentQuestProgress)
    query = query.filter(and_(models.StudentQuestProgress.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        student_quest_progress_deleted = record_to_delete.to_dict()
    else:
        student_quest_progress_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"student_quest_progress_deleted": student_quest_progress_deleted},
    }
    return res


async def post_students(
    request: Request,
    db: Session,
    raw_data: schemas.PostStudents,
):
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    grade: Union[int, float] = raw_data.grade
    board: str = raw_data.board
    total_xp: Union[int, float] = raw_data.total_xp
    current_level: Union[int, float] = raw_data.current_level
    streak_count: Union[int, float] = raw_data.streak_count
    avatar_config: str = raw_data.avatar_config
    last_active_at_dt: str = convert_to_datetime(raw_data.last_active_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "board": board,
        "grade": grade,
        "user_id": user_id,
        "total_xp": total_xp,
        "streak_count": streak_count,
        "avatar_config": avatar_config,
        "created_at_dt": created_at_dt,
        "current_level": current_level,
        "last_active_at_dt": last_active_at_dt,
    }
    new_students = models.Students(**record_to_be_added)
    db.add(new_students)
    db.commit()
    db.refresh(new_students)
    students_inserted_record = new_students.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"students_inserted_record": students_inserted_record},
    }
    return res


async def put_students_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStudentsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    grade: Union[int, float] = raw_data.grade
    board: str = raw_data.board
    total_xp: Union[int, float] = raw_data.total_xp
    current_level: Union[int, float] = raw_data.current_level
    streak_count: Union[int, float] = raw_data.streak_count
    avatar_config: str = raw_data.avatar_config
    last_active_at_dt: str = convert_to_datetime(raw_data.last_active_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Students)
    query = query.filter(and_(models.Students.id == id))
    students_edited_record = query.first()

    if students_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "board": board,
            "grade": grade,
            "user_id": user_id,
            "total_xp": total_xp,
            "streak_count": streak_count,
            "avatar_config": avatar_config,
            "created_at_dt": created_at_dt,
            "current_level": current_level,
            "last_active_at_dt": last_active_at_dt,
        }.items():
            setattr(students_edited_record, key, value)

        db.commit()

        db.refresh(students_edited_record)

        students_edited_record = (
            students_edited_record.to_dict()
            if hasattr(students_edited_record, "to_dict")
            else vars(students_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"students_edited_record": students_edited_record},
    }
    return res


async def delete_students_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Students)
    query = query.filter(and_(models.Students.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        students_deleted = record_to_delete.to_dict()
    else:
        students_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"students_deleted": students_deleted},
    }
    return res


async def put_teacher_class_assignments_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTeacherClassAssignmentsId,
):
    id: str = raw_data.id
    teacher_id: Union[int, float] = raw_data.teacher_id
    grade: Union[int, float] = raw_data.grade
    subject_id: Union[int, float] = raw_data.subject_id
    class_section: str = raw_data.class_section
    school_name: str = raw_data.school_name
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.TeacherClassAssignments)
    query = query.filter(and_(models.TeacherClassAssignments.id == id))
    teacher_class_assignments_edited_record = query.first()

    if teacher_class_assignments_edited_record:
        for key, value in {
            "id": id,
            "grade": grade,
            "subject_id": subject_id,
            "teacher_id": teacher_id,
            "school_name": school_name,
            "class_section": class_section,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(teacher_class_assignments_edited_record, key, value)

        db.commit()

        db.refresh(teacher_class_assignments_edited_record)

        teacher_class_assignments_edited_record = (
            teacher_class_assignments_edited_record.to_dict()
            if hasattr(teacher_class_assignments_edited_record, "to_dict")
            else vars(teacher_class_assignments_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "teacher_class_assignments_edited_record": teacher_class_assignments_edited_record
        },
    }
    return res


async def delete_teacher_class_assignments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TeacherClassAssignments)
    query = query.filter(and_(models.TeacherClassAssignments.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        teacher_class_assignments_deleted = record_to_delete.to_dict()
    else:
        teacher_class_assignments_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "teacher_class_assignments_deleted": teacher_class_assignments_deleted
        },
    }
    return res


async def put_duels_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDuelsId,
):
    id: str = raw_data.id
    challenger_student_id: Union[int, float] = raw_data.challenger_student_id
    opponent_student_id: Union[int, float] = raw_data.opponent_student_id
    subject_id: Union[int, float] = raw_data.subject_id
    status: str = raw_data.status
    challenger_score: Union[int, float] = raw_data.challenger_score
    opponent_score: Union[int, float] = raw_data.opponent_score
    winner_student_id: Union[int, float] = raw_data.winner_student_id
    started_at_dt: str = convert_to_datetime(raw_data.started_at_dt)
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Duels)
    query = query.filter(and_(models.Duels.id == id))
    duels_edited_record = query.first()

    if duels_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "subject_id": subject_id,
            "created_at_dt": created_at_dt,
            "started_at_dt": started_at_dt,
            "opponent_score": opponent_score,
            "completed_at_dt": completed_at_dt,
            "challenger_score": challenger_score,
            "winner_student_id": winner_student_id,
            "opponent_student_id": opponent_student_id,
            "challenger_student_id": challenger_student_id,
        }.items():
            setattr(duels_edited_record, key, value)

        db.commit()

        db.refresh(duels_edited_record)

        duels_edited_record = (
            duels_edited_record.to_dict()
            if hasattr(duels_edited_record, "to_dict")
            else vars(duels_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"duels_edited_record": duels_edited_record},
    }
    return res


async def delete_duels_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Duels)
    query = query.filter(and_(models.Duels.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        duels_deleted = record_to_delete.to_dict()
    else:
        duels_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"duels_deleted": duels_deleted},
    }
    return res


async def put_tournament_participants_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTournamentParticipantsId,
):
    id: str = raw_data.id
    tournament_id: Union[int, float] = raw_data.tournament_id
    student_id: Union[int, float] = raw_data.student_id
    score: Union[int, float] = raw_data.score
    rank: Union[int, float] = raw_data.rank
    joined_at_dt: str = convert_to_datetime(raw_data.joined_at_dt)

    query = db.query(models.TournamentParticipants)
    query = query.filter(and_(models.TournamentParticipants.id == id))
    tournament_participants_edited_record = query.first()

    if tournament_participants_edited_record:
        for key, value in {
            "id": id,
            "rank": rank,
            "score": score,
            "student_id": student_id,
            "joined_at_dt": joined_at_dt,
            "tournament_id": tournament_id,
        }.items():
            setattr(tournament_participants_edited_record, key, value)

        db.commit()

        db.refresh(tournament_participants_edited_record)

        tournament_participants_edited_record = (
            tournament_participants_edited_record.to_dict()
            if hasattr(tournament_participants_edited_record, "to_dict")
            else vars(tournament_participants_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "tournament_participants_edited_record": tournament_participants_edited_record
        },
    }
    return res


async def delete_tournament_participants_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TournamentParticipants)
    query = query.filter(and_(models.TournamentParticipants.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        tournament_participants_deleted = record_to_delete.to_dict()
    else:
        tournament_participants_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tournament_participants_deleted": tournament_participants_deleted},
    }
    return res


async def get_xp_history_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.XpHistory)
    query = query.filter(and_(models.XpHistory.id == id))

    xp_history_one = query.first()

    xp_history_one = (
        (
            xp_history_one.to_dict()
            if hasattr(xp_history_one, "to_dict")
            else vars(xp_history_one)
        )
        if xp_history_one
        else xp_history_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"xp_history_one": xp_history_one},
    }
    return res


async def post_xp_history(
    request: Request,
    db: Session,
    raw_data: schemas.PostXpHistory,
):
    student_id: Union[int, float] = raw_data.student_id
    xp_delta: Union[int, float] = raw_data.xp_delta
    source_type: str = raw_data.source_type
    source_id: Union[int, float] = raw_data.source_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "xp_delta": xp_delta,
        "source_id": source_id,
        "student_id": student_id,
        "source_type": source_type,
        "created_at_dt": created_at_dt,
    }
    new_xp_history = models.XpHistory(**record_to_be_added)
    db.add(new_xp_history)
    db.commit()
    db.refresh(new_xp_history)
    xp_history_inserted_record = new_xp_history.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"xp_history_inserted_record": xp_history_inserted_record},
    }
    return res


async def put_xp_history_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutXpHistoryId,
):
    id: str = raw_data.id
    student_id: Union[int, float] = raw_data.student_id
    xp_delta: Union[int, float] = raw_data.xp_delta
    source_type: str = raw_data.source_type
    source_id: Union[int, float] = raw_data.source_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.XpHistory)
    query = query.filter(and_(models.XpHistory.id == id))
    xp_history_edited_record = query.first()

    if xp_history_edited_record:
        for key, value in {
            "id": id,
            "xp_delta": xp_delta,
            "source_id": source_id,
            "student_id": student_id,
            "source_type": source_type,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(xp_history_edited_record, key, value)

        db.commit()

        db.refresh(xp_history_edited_record)

        xp_history_edited_record = (
            xp_history_edited_record.to_dict()
            if hasattr(xp_history_edited_record, "to_dict")
            else vars(xp_history_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"xp_history_edited_record": xp_history_edited_record},
    }
    return res


async def delete_xp_history_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.XpHistory)
    query = query.filter(and_(models.XpHistory.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        xp_history_deleted = record_to_delete.to_dict()
    else:
        xp_history_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"xp_history_deleted": xp_history_deleted},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res
