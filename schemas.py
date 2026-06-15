from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Achievements(BaseModel):
    name: str
    description: Optional[str]=None
    badge_icon_url: Optional[str]=None
    xp_threshold: Optional[Union[int, float]]=None
    subject_id: Optional[Union[int, float]]=None
    achievement_type: str
    created_at_dt: Optional[Any]=None


class ReadAchievements(BaseModel):
    name: str
    description: Optional[str]=None
    badge_icon_url: Optional[str]=None
    xp_threshold: Optional[Union[int, float]]=None
    subject_id: Optional[Union[int, float]]=None
    achievement_type: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class AvatarItems(BaseModel):
    name: str
    item_type: str
    rarity: str
    unlock_xp_threshold: Optional[Union[int, float]]=None
    image_url: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadAvatarItems(BaseModel):
    name: str
    item_type: str
    rarity: str
    unlock_xp_threshold: Optional[Union[int, float]]=None
    image_url: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class DailyChallenges(BaseModel):
    title: str
    description: Optional[str]=None
    subject_id: Optional[Union[int, float]]=None
    xp_reward: int
    challenge_date: str
    content_blocks: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadDailyChallenges(BaseModel):
    title: str
    description: Optional[str]=None
    subject_id: Optional[Union[int, float]]=None
    xp_reward: int
    challenge_date: str
    content_blocks: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Duels(BaseModel):
    challenger_student_id: int
    opponent_student_id: int
    subject_id: int
    status: str
    challenger_score: int
    opponent_score: int
    winner_student_id: Optional[Union[int, float]]=None
    started_at_dt: Optional[Any]=None
    completed_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadDuels(BaseModel):
    challenger_student_id: int
    opponent_student_id: int
    subject_id: int
    status: str
    challenger_score: int
    opponent_score: int
    winner_student_id: Optional[Union[int, float]]=None
    started_at_dt: Optional[Any]=None
    completed_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ExitQuizQuestions(BaseModel):
    session_id: int
    quest_id: int
    question_text: str
    options: str
    correct_option_index: int
    student_answer_index: Optional[Union[int, float]]=None
    is_correct: Optional[Union[int, float]]=None
    time_taken_seconds: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadExitQuizQuestions(BaseModel):
    session_id: int
    quest_id: int
    question_text: str
    options: str
    correct_option_index: int
    student_answer_index: Optional[Union[int, float]]=None
    is_correct: Optional[Union[int, float]]=None
    time_taken_seconds: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Quests(BaseModel):
    subject_id: int
    title: str
    difficulty_tier: str
    content_blocks: Optional[str]=None
    xp_reward: int
    order_index: int
    created_at_dt: Optional[Any]=None


class ReadQuests(BaseModel):
    subject_id: int
    title: str
    difficulty_tier: str
    content_blocks: Optional[str]=None
    xp_reward: int
    order_index: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Scoreboard(BaseModel):
    student_id: int
    total_xp: int
    weekly_xp: int
    global_rank: int
    class_rank: int
    school_rank: int
    last_updated_dt: Optional[Any]=None


class ReadScoreboard(BaseModel):
    student_id: int
    total_xp: int
    weekly_xp: int
    global_rank: int
    class_rank: int
    school_rank: int
    last_updated_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SessionQuests(BaseModel):
    session_id: int
    quest_id: int
    created_at_dt: Optional[Any]=None


class ReadSessionQuests(BaseModel):
    session_id: int
    quest_id: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Sessions(BaseModel):
    student_id: int
    subject_id: int
    exit_quiz_score: int
    xp_earned: int
    questions_attempted: int
    correct_answers: int
    streak_bonus_xp: int
    session_start_dt: Optional[Any]=None
    session_end_dt: Optional[Any]=None


class ReadSessions(BaseModel):
    student_id: int
    subject_id: int
    exit_quiz_score: int
    xp_earned: int
    questions_attempted: int
    correct_answers: int
    streak_bonus_xp: int
    session_start_dt: Optional[Any]=None
    session_end_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class StudentAchievements(BaseModel):
    student_id: int
    achievement_id: int
    earned_at_dt: Optional[Any]=None


class ReadStudentAchievements(BaseModel):
    student_id: int
    achievement_id: int
    earned_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class StudentAvatarItems(BaseModel):
    student_id: int
    avatar_item_id: int
    is_equipped: int
    unlocked_at_dt: Optional[Any]=None


class ReadStudentAvatarItems(BaseModel):
    student_id: int
    avatar_item_id: int
    is_equipped: int
    unlocked_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class StudentDailyChallengeAttempts(BaseModel):
    student_id: int
    daily_challenge_id: int
    score: int
    xp_earned: int
    is_completed: int
    attempted_at_dt: Optional[Any]=None


class ReadStudentDailyChallengeAttempts(BaseModel):
    student_id: int
    daily_challenge_id: int
    score: int
    xp_earned: int
    is_completed: int
    attempted_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class StudentQuestProgress(BaseModel):
    student_id: int
    quest_id: int
    is_completed: int
    xp_earned: int
    completed_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadStudentQuestProgress(BaseModel):
    student_id: int
    quest_id: int
    is_completed: int
    xp_earned: int
    completed_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Students(BaseModel):
    user_id: int
    name: str
    grade: int
    board: str
    total_xp: int
    current_level: int
    streak_count: int
    avatar_config: Optional[str]=None
    last_active_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadStudents(BaseModel):
    user_id: int
    name: str
    grade: int
    board: str
    total_xp: int
    current_level: int
    streak_count: int
    avatar_config: Optional[str]=None
    last_active_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Subjects(BaseModel):
    name: str
    grade: int
    world_theme: Optional[str]=None
    description: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadSubjects(BaseModel):
    name: str
    grade: int
    world_theme: Optional[str]=None
    description: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class TeacherClassAssignments(BaseModel):
    teacher_id: int
    grade: int
    subject_id: int
    class_section: Optional[str]=None
    school_name: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadTeacherClassAssignments(BaseModel):
    teacher_id: int
    grade: int
    subject_id: int
    class_section: Optional[str]=None
    school_name: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class TeacherQuestAssignments(BaseModel):
    teacher_id: int
    quest_id: int
    assigned_to_grade: int
    assigned_to_section: Optional[str]=None
    is_locked: int
    assigned_at_dt: Optional[Any]=None


class ReadTeacherQuestAssignments(BaseModel):
    teacher_id: int
    quest_id: int
    assigned_to_grade: int
    assigned_to_section: Optional[str]=None
    is_locked: int
    assigned_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Teachers(BaseModel):
    user_id: int
    name: str
    school_name: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadTeachers(BaseModel):
    user_id: int
    name: str
    school_name: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class TournamentParticipants(BaseModel):
    tournament_id: int
    student_id: int
    score: int
    rank: Optional[Union[int, float]]=None
    joined_at_dt: Optional[Any]=None


class ReadTournamentParticipants(BaseModel):
    tournament_id: int
    student_id: int
    score: int
    rank: Optional[Union[int, float]]=None
    joined_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Tournaments(BaseModel):
    title: str
    subject_id: int
    start_dt: Any
    end_dt: Any
    xp_reward_first: int
    xp_reward_second: int
    xp_reward_third: int
    avatar_reward_item_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadTournaments(BaseModel):
    title: str
    subject_id: int
    start_dt: Any
    end_dt: Any
    xp_reward_first: int
    xp_reward_second: int
    xp_reward_third: int
    avatar_reward_item_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class XpHistory(BaseModel):
    student_id: int
    xp_delta: int
    source_type: str
    source_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadXpHistory(BaseModel):
    student_id: int
    xp_delta: int
    source_type: str
    source_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostTeacherClassAssignments(BaseModel):
    teacher_id: Union[int, float] = Field(...)
    grade: Union[int, float] = Field(...)
    subject_id: Union[int, float] = Field(...)
    class_section: Optional[str]=None
    school_name: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostTournamentParticipants(BaseModel):
    tournament_id: Union[int, float] = Field(...)
    student_id: Union[int, float] = Field(...)
    score: Union[int, float] = Field(...)
    rank: Optional[Union[int, float]]=None
    joined_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostTeacherQuestAssignments(BaseModel):
    teacher_id: Union[int, float] = Field(...)
    quest_id: Union[int, float] = Field(...)
    assigned_to_grade: Union[int, float] = Field(...)
    assigned_to_section: Optional[str]=None
    is_locked: Union[int, float] = Field(...)
    assigned_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostStudentAvatarItems(BaseModel):
    student_id: Union[int, float] = Field(...)
    avatar_item_id: Union[int, float] = Field(...)
    is_equipped: Union[int, float] = Field(...)
    unlocked_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStudentAvatarItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    student_id: Union[int, float] = Field(...)
    avatar_item_id: Union[int, float] = Field(...)
    is_equipped: Union[int, float] = Field(...)
    unlocked_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAchievements(BaseModel):
    name: str = Field(..., max_length=150)
    description: Optional[str]=None
    badge_icon_url: Optional[str]=None
    xp_threshold: Optional[Union[int, float]]=None
    subject_id: Optional[Union[int, float]]=None
    achievement_type: str = Field(..., max_length=30)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAchievementsId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=150)
    description: Optional[str]=None
    badge_icon_url: Optional[str]=None
    xp_threshold: Optional[Union[int, float]]=None
    subject_id: Optional[Union[int, float]]=None
    achievement_type: str = Field(..., max_length=30)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSessions(BaseModel):
    student_id: Union[int, float] = Field(...)
    subject_id: Union[int, float] = Field(...)
    exit_quiz_score: Union[int, float] = Field(...)
    xp_earned: Union[int, float] = Field(...)
    questions_attempted: Union[int, float] = Field(...)
    correct_answers: Union[int, float] = Field(...)
    streak_bonus_xp: Union[int, float] = Field(...)
    session_start_dt: Optional[str]=None
    session_end_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostDuels(BaseModel):
    challenger_student_id: Union[int, float] = Field(...)
    opponent_student_id: Union[int, float] = Field(...)
    subject_id: Union[int, float] = Field(...)
    status: str = Field(..., max_length=20)
    challenger_score: Union[int, float] = Field(...)
    opponent_score: Union[int, float] = Field(...)
    winner_student_id: Optional[Union[int, float]]=None
    started_at_dt: Optional[str]=None
    completed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSubjects(BaseModel):
    name: str = Field(..., max_length=100)
    grade: Union[int, float] = Field(...)
    world_theme: Optional[str]=None
    description: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSubjectsId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    grade: Union[int, float] = Field(...)
    world_theme: Optional[str]=None
    description: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSessionQuests(BaseModel):
    session_id: Union[int, float] = Field(...)
    quest_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSessionQuestsId(BaseModel):
    id: str = Field(..., max_length=100)
    session_id: Union[int, float] = Field(...)
    quest_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostExitQuizQuestions(BaseModel):
    session_id: Union[int, float] = Field(...)
    quest_id: Union[int, float] = Field(...)
    question_text: str = Field(..., max_length=100)
    options: str = Field(..., max_length=100)
    correct_option_index: Union[int, float] = Field(...)
    student_answer_index: Optional[Union[int, float]]=None
    is_correct: Optional[Union[int, float]]=None
    time_taken_seconds: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutExitQuizQuestionsId(BaseModel):
    id: str = Field(..., max_length=100)
    session_id: Union[int, float] = Field(...)
    quest_id: Union[int, float] = Field(...)
    question_text: str = Field(..., max_length=100)
    options: str = Field(..., max_length=100)
    correct_option_index: Union[int, float] = Field(...)
    student_answer_index: Optional[Union[int, float]]=None
    is_correct: Optional[Union[int, float]]=None
    time_taken_seconds: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSessionsId(BaseModel):
    id: str = Field(..., max_length=100)
    student_id: Union[int, float] = Field(...)
    subject_id: Union[int, float] = Field(...)
    exit_quiz_score: Union[int, float] = Field(...)
    xp_earned: Union[int, float] = Field(...)
    questions_attempted: Union[int, float] = Field(...)
    correct_answers: Union[int, float] = Field(...)
    streak_bonus_xp: Union[int, float] = Field(...)
    session_start_dt: Optional[str]=None
    session_end_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutTeacherQuestAssignmentsId(BaseModel):
    id: str = Field(..., max_length=100)
    teacher_id: Union[int, float] = Field(...)
    quest_id: Union[int, float] = Field(...)
    assigned_to_grade: Union[int, float] = Field(...)
    assigned_to_section: Optional[str]=None
    is_locked: Union[int, float] = Field(...)
    assigned_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostTournaments(BaseModel):
    title: str = Field(..., max_length=255)
    subject_id: Union[int, float] = Field(...)
    start_dt: str = Field(..., max_length=100)
    end_dt: str = Field(..., max_length=100)
    xp_reward_first: Union[int, float] = Field(...)
    xp_reward_second: Union[int, float] = Field(...)
    xp_reward_third: Union[int, float] = Field(...)
    avatar_reward_item_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutTournamentsId(BaseModel):
    id: str = Field(..., max_length=100)
    title: str = Field(..., max_length=255)
    subject_id: Union[int, float] = Field(...)
    start_dt: str = Field(..., max_length=100)
    end_dt: str = Field(..., max_length=100)
    xp_reward_first: Union[int, float] = Field(...)
    xp_reward_second: Union[int, float] = Field(...)
    xp_reward_third: Union[int, float] = Field(...)
    avatar_reward_item_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAvatarItems(BaseModel):
    name: str = Field(..., max_length=150)
    item_type: str = Field(..., max_length=30)
    rarity: str = Field(..., max_length=20)
    unlock_xp_threshold: Optional[Union[int, float]]=None
    image_url: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAvatarItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=150)
    item_type: str = Field(..., max_length=30)
    rarity: str = Field(..., max_length=20)
    unlock_xp_threshold: Optional[Union[int, float]]=None
    image_url: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostScoreboard(BaseModel):
    student_id: Union[int, float] = Field(...)
    total_xp: Union[int, float] = Field(...)
    weekly_xp: Union[int, float] = Field(...)
    global_rank: Union[int, float] = Field(...)
    class_rank: Union[int, float] = Field(...)
    school_rank: Union[int, float] = Field(...)
    last_updated_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutScoreboardId(BaseModel):
    id: str = Field(..., max_length=100)
    student_id: Union[int, float] = Field(...)
    total_xp: Union[int, float] = Field(...)
    weekly_xp: Union[int, float] = Field(...)
    global_rank: Union[int, float] = Field(...)
    class_rank: Union[int, float] = Field(...)
    school_rank: Union[int, float] = Field(...)
    last_updated_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostQuests(BaseModel):
    subject_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=255)
    difficulty_tier: str = Field(..., max_length=20)
    content_blocks: Optional[str]=None
    xp_reward: Union[int, float] = Field(...)
    order_index: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutQuestsId(BaseModel):
    id: str = Field(..., max_length=100)
    subject_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=255)
    difficulty_tier: str = Field(..., max_length=20)
    content_blocks: Optional[str]=None
    xp_reward: Union[int, float] = Field(...)
    order_index: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostStudentQuestProgress(BaseModel):
    student_id: Union[int, float] = Field(...)
    quest_id: Union[int, float] = Field(...)
    is_completed: Union[int, float] = Field(...)
    xp_earned: Union[int, float] = Field(...)
    completed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStudentQuestProgressId(BaseModel):
    id: str = Field(..., max_length=100)
    student_id: Union[int, float] = Field(...)
    quest_id: Union[int, float] = Field(...)
    is_completed: Union[int, float] = Field(...)
    xp_earned: Union[int, float] = Field(...)
    completed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostStudentAchievements(BaseModel):
    student_id: Union[int, float] = Field(...)
    achievement_id: Union[int, float] = Field(...)
    earned_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStudentAchievementsId(BaseModel):
    id: str = Field(..., max_length=100)
    student_id: Union[int, float] = Field(...)
    achievement_id: Union[int, float] = Field(...)
    earned_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostTeachers(BaseModel):
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    school_name: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutTeachersId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    school_name: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostStudentDailyChallengeAttempts(BaseModel):
    student_id: Union[int, float] = Field(...)
    daily_challenge_id: Union[int, float] = Field(...)
    score: Union[int, float] = Field(...)
    xp_earned: Union[int, float] = Field(...)
    is_completed: Union[int, float] = Field(...)
    attempted_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStudentDailyChallengeAttemptsId(BaseModel):
    id: str = Field(..., max_length=100)
    student_id: Union[int, float] = Field(...)
    daily_challenge_id: Union[int, float] = Field(...)
    score: Union[int, float] = Field(...)
    xp_earned: Union[int, float] = Field(...)
    is_completed: Union[int, float] = Field(...)
    attempted_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostDailyChallenges(BaseModel):
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    subject_id: Optional[Union[int, float]]=None
    xp_reward: Union[int, float] = Field(...)
    challenge_date: str = Field(..., max_length=100)
    content_blocks: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDailyChallengesId(BaseModel):
    id: str = Field(..., max_length=100)
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    subject_id: Optional[Union[int, float]]=None
    xp_reward: Union[int, float] = Field(...)
    challenge_date: str = Field(..., max_length=100)
    content_blocks: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostStudents(BaseModel):
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    grade: Union[int, float] = Field(...)
    board: str = Field(..., max_length=20)
    total_xp: Union[int, float] = Field(...)
    current_level: Union[int, float] = Field(...)
    streak_count: Union[int, float] = Field(...)
    avatar_config: Optional[str]=None
    last_active_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStudentsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    grade: Union[int, float] = Field(...)
    board: str = Field(..., max_length=20)
    total_xp: Union[int, float] = Field(...)
    current_level: Union[int, float] = Field(...)
    streak_count: Union[int, float] = Field(...)
    avatar_config: Optional[str]=None
    last_active_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutTeacherClassAssignmentsId(BaseModel):
    id: str = Field(..., max_length=100)
    teacher_id: Union[int, float] = Field(...)
    grade: Union[int, float] = Field(...)
    subject_id: Union[int, float] = Field(...)
    class_section: Optional[str]=None
    school_name: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDuelsId(BaseModel):
    id: str = Field(..., max_length=100)
    challenger_student_id: Union[int, float] = Field(...)
    opponent_student_id: Union[int, float] = Field(...)
    subject_id: Union[int, float] = Field(...)
    status: str = Field(..., max_length=20)
    challenger_score: Union[int, float] = Field(...)
    opponent_score: Union[int, float] = Field(...)
    winner_student_id: Optional[Union[int, float]]=None
    started_at_dt: Optional[str]=None
    completed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutTournamentParticipantsId(BaseModel):
    id: str = Field(..., max_length=100)
    tournament_id: Union[int, float] = Field(...)
    student_id: Union[int, float] = Field(...)
    score: Union[int, float] = Field(...)
    rank: Optional[Union[int, float]]=None
    joined_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostXpHistory(BaseModel):
    student_id: Union[int, float] = Field(...)
    xp_delta: Union[int, float] = Field(...)
    source_type: str = Field(..., max_length=30)
    source_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutXpHistoryId(BaseModel):
    id: str = Field(..., max_length=100)
    student_id: Union[int, float] = Field(...)
    xp_delta: Union[int, float] = Field(...)
    source_type: str = Field(..., max_length=30)
    source_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetTournamentParticipantsIdQueryParams(BaseModel):
    """Query parameter validation for get_tournament_participants_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetTeacherClassAssignmentsIdQueryParams(BaseModel):
    """Query parameter validation for get_teacher_class_assignments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetScoreboardIdQueryParams(BaseModel):
    """Query parameter validation for get_scoreboard_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetTeacherQuestAssignmentsIdQueryParams(BaseModel):
    """Query parameter validation for get_teacher_quest_assignments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetStudentAchievementsIdQueryParams(BaseModel):
    """Query parameter validation for get_student_achievements_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetStudentAvatarItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_student_avatar_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAchievementsIdQueryParams(BaseModel):
    """Query parameter validation for get_achievements_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSessionsIdQueryParams(BaseModel):
    """Query parameter validation for get_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetDuelsIdQueryParams(BaseModel):
    """Query parameter validation for get_duels_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStudentAvatarItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_student_avatar_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSubjectsIdQueryParams(BaseModel):
    """Query parameter validation for get_subjects_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSessionQuestsIdQueryParams(BaseModel):
    """Query parameter validation for get_session_quests_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSessionQuestsIdQueryParams(BaseModel):
    """Query parameter validation for delete_session_quests_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetExitQuizQuestionsIdQueryParams(BaseModel):
    """Query parameter validation for get_exit_quiz_questions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteExitQuizQuestionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_exit_quiz_questions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSessionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetTeachersIdQueryParams(BaseModel):
    """Query parameter validation for get_teachers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetTournamentsIdQueryParams(BaseModel):
    """Query parameter validation for get_tournaments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteTournamentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_tournaments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAvatarItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_avatar_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAvatarItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_avatar_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAchievementsIdQueryParams(BaseModel):
    """Query parameter validation for delete_achievements_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSubjectsIdQueryParams(BaseModel):
    """Query parameter validation for delete_subjects_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteScoreboardIdQueryParams(BaseModel):
    """Query parameter validation for delete_scoreboard_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetQuestsIdQueryParams(BaseModel):
    """Query parameter validation for get_quests_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteQuestsIdQueryParams(BaseModel):
    """Query parameter validation for delete_quests_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetStudentQuestProgressIdQueryParams(BaseModel):
    """Query parameter validation for get_student_quest_progress_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetStudentsIdQueryParams(BaseModel):
    """Query parameter validation for get_students_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStudentAchievementsIdQueryParams(BaseModel):
    """Query parameter validation for delete_student_achievements_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteTeachersIdQueryParams(BaseModel):
    """Query parameter validation for delete_teachers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetStudentDailyChallengeAttemptsIdQueryParams(BaseModel):
    """Query parameter validation for get_student_daily_challenge_attempts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStudentDailyChallengeAttemptsIdQueryParams(BaseModel):
    """Query parameter validation for delete_student_daily_challenge_attempts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteTeacherQuestAssignmentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_teacher_quest_assignments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetDailyChallengesIdQueryParams(BaseModel):
    """Query parameter validation for get_daily_challenges_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDailyChallengesIdQueryParams(BaseModel):
    """Query parameter validation for delete_daily_challenges_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStudentQuestProgressIdQueryParams(BaseModel):
    """Query parameter validation for delete_student_quest_progress_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStudentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_students_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteTeacherClassAssignmentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_teacher_class_assignments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDuelsIdQueryParams(BaseModel):
    """Query parameter validation for delete_duels_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteTournamentParticipantsIdQueryParams(BaseModel):
    """Query parameter validation for delete_tournament_participants_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetXpHistoryIdQueryParams(BaseModel):
    """Query parameter validation for get_xp_history_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteXpHistoryIdQueryParams(BaseModel):
    """Query parameter validation for delete_xp_history_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
