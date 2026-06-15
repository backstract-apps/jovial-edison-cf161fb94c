from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class Achievements(Base):
    __tablename__ = "achievements"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    description = Column(String, nullable=True)
    badge_icon_url = Column(String, nullable=True)
    xp_threshold = Column(Integer, nullable=True)
    subject_id = Column(Integer, nullable=True)
    achievement_type = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class AvatarItems(Base):
    __tablename__ = "avatar_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    item_type = Column(String)
    rarity = Column(String)
    unlock_xp_threshold = Column(Integer, nullable=True)
    image_url = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class DailyChallenges(Base):
    __tablename__ = "daily_challenges"

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String)
    description = Column(String, nullable=True)
    subject_id = Column(Integer, nullable=True)
    xp_reward = Column(Integer)
    challenge_date = Column(String)
    content_blocks = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Duels(Base):
    __tablename__ = "duels"

    id = Column(Integer, primary_key=True, autoincrement=True)
    challenger_student_id = Column(Integer)
    opponent_student_id = Column(Integer)
    subject_id = Column(Integer)
    status = Column(String)
    challenger_score = Column(Integer)
    opponent_score = Column(Integer)
    winner_student_id = Column(Integer, nullable=True)
    started_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    completed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ExitQuizQuestions(Base):
    __tablename__ = "exit_quiz_questions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(Integer)
    quest_id = Column(Integer)
    question_text = Column(String)
    options = Column(String)
    correct_option_index = Column(Integer)
    student_answer_index = Column(Integer, nullable=True)
    is_correct = Column(Integer, nullable=True)
    time_taken_seconds = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Quests(Base):
    __tablename__ = "quests"

    id = Column(Integer, primary_key=True, autoincrement=True)
    subject_id = Column(Integer)
    title = Column(String)
    difficulty_tier = Column(String)
    content_blocks = Column(String, nullable=True)
    xp_reward = Column(Integer)
    order_index = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Scoreboard(Base):
    __tablename__ = "scoreboard"

    id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(Integer)
    total_xp = Column(Integer)
    weekly_xp = Column(Integer)
    global_rank = Column(Integer)
    class_rank = Column(Integer)
    school_rank = Column(Integer)
    last_updated_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SessionQuests(Base):
    __tablename__ = "session_quests"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(Integer)
    quest_id = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Sessions(Base):
    __tablename__ = "sessions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(Integer)
    subject_id = Column(Integer)
    exit_quiz_score = Column(Integer)
    xp_earned = Column(Integer)
    questions_attempted = Column(Integer)
    correct_answers = Column(Integer)
    streak_bonus_xp = Column(Integer)
    session_start_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    session_end_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class StudentAchievements(Base):
    __tablename__ = "student_achievements"

    id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(Integer)
    achievement_id = Column(Integer)
    earned_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class StudentAvatarItems(Base):
    __tablename__ = "student_avatar_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(Integer)
    avatar_item_id = Column(Integer)
    is_equipped = Column(Integer)
    unlocked_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class StudentDailyChallengeAttempts(Base):
    __tablename__ = "student_daily_challenge_attempts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(Integer)
    daily_challenge_id = Column(Integer)
    score = Column(Integer)
    xp_earned = Column(Integer)
    is_completed = Column(Integer)
    attempted_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class StudentQuestProgress(Base):
    __tablename__ = "student_quest_progress"

    id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(Integer)
    quest_id = Column(Integer)
    is_completed = Column(Integer)
    xp_earned = Column(Integer)
    completed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Students(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    name = Column(String)
    grade = Column(Integer)
    board = Column(String)
    total_xp = Column(Integer)
    current_level = Column(Integer)
    streak_count = Column(Integer)
    avatar_config = Column(String, nullable=True)
    last_active_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Subjects(Base):
    __tablename__ = "subjects"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    grade = Column(Integer)
    world_theme = Column(String, nullable=True)
    description = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class TeacherClassAssignments(Base):
    __tablename__ = "teacher_class_assignments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    teacher_id = Column(Integer)
    grade = Column(Integer)
    subject_id = Column(Integer)
    class_section = Column(String, nullable=True)
    school_name = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class TeacherQuestAssignments(Base):
    __tablename__ = "teacher_quest_assignments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    teacher_id = Column(Integer)
    quest_id = Column(Integer)
    assigned_to_grade = Column(Integer)
    assigned_to_section = Column(String, nullable=True)
    is_locked = Column(Integer)
    assigned_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Teachers(Base):
    __tablename__ = "teachers"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    name = Column(String)
    school_name = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class TournamentParticipants(Base):
    __tablename__ = "tournament_participants"

    id = Column(Integer, primary_key=True, autoincrement=True)
    tournament_id = Column(Integer)
    student_id = Column(Integer)
    score = Column(Integer)
    rank = Column(Integer, nullable=True)
    joined_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Tournaments(Base):
    __tablename__ = "tournaments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String)
    subject_id = Column(Integer)
    start_dt = Column(DateTime, server_default=text_sql("now()"))
    end_dt = Column(DateTime, server_default=text_sql("now()"))
    xp_reward_first = Column(Integer)
    xp_reward_second = Column(Integer)
    xp_reward_third = Column(Integer)
    avatar_reward_item_id = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class XpHistory(Base):
    __tablename__ = "xp_history"

    id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(Integer)
    xp_delta = Column(Integer)
    source_type = Column(String)
    source_id = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


