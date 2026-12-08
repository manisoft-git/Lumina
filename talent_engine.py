#!/usr/bin/env python3
"""
Lumina Cognitive Talent Discovery Engine
Synthesizes student game performance into standardized cognitive domains:
1. Motor Cadence & Processing Speed (Typing WPM, consistency, reaction baseline)
2. Quantitative Agility (Mental arithmetic, accuracy under time pressure)
3. Working Memory & Sequence Span (Pattern recall, sequence length)
4. Perceptual Reflexes (Reaction latency in milliseconds)
5. Inductive Logic & Spatial Reasoning (Pattern matching, visual logic)
6. Strategic Foresight & Game Theory (Chess & Checkers ELO, win ratios)
7. Verbal Processing & Lexical Fluency (Word Blitz vocabulary volume, typing accuracy)
"""
import math
import hashlib
import time
from datetime import datetime
from db import db_fetchone, db_fetchall

COGNITIVE_ARCHETYPES = {
    "algorithmic_architect": {
        "title": "Algorithmic Architect",
        "badge": "⚡",
        "tagline": "Exceptional mathematical agility, inductive logic, and structured problem-solving.",
        "domains": ["Quantitative Agility", "Inductive Logic", "Strategic Foresight"],
        "careers": [
            {"field": "Distributed Systems & Algorithms", "majors": "EECS / Computer Science", "sample_role": "High-Performance Systems Architect"},
            {"field": "Machine Learning & Neural Architecture", "majors": "Artificial Intelligence / Applied Math", "sample_role": "Foundational Model Researcher"},
            {"field": "Quantitative Finance & Trading Systems", "majors": "Mathematical Finance / Statistics", "sample_role": "Algorithmic Quantitative Strategist"}
        ]
    },
    "strategic_grandmaster": {
        "title": "Strategic Grandmaster",
        "badge": "♟️",
        "tagline": "Deep forward planning, positional evaluation, and complex working memory.",
        "domains": ["Strategic Foresight", "Working Memory", "Inductive Logic"],
        "careers": [
            {"field": "Autonomous Robotics & Control", "majors": "Robotics / Mechanical Engineering", "sample_role": "Autonomous Navigation Architect"},
            {"field": "Game Theory & Economics", "majors": "Economics & Computation", "sample_role": "Mechanism Design & Policy Strategist"},
            {"field": "Cybersecurity & Threat Defense", "majors": "Cybersecurity / Information Assurance", "sample_role": "Red-Team Systems Strategist"}
        ]
    },
    "rapid_response_operator": {
        "title": "Rapid Response Operator",
        "badge": "🎯",
        "tagline": "Sub-200ms perceptual latency, hyper-fast motor cadence, and high accuracy under pressure.",
        "domains": ["Perceptual Reflexes", "Processing Speed", "Quantitative Agility"],
        "careers": [
            {"field": "Real-Time Critical Infrastructure", "majors": "Aerospace / Computer Engineering", "sample_role": "Flight Avionics Operations Engineer"},
            {"field": "High-Frequency Tech Operations", "majors": "Network Systems / Cloud Infrastructure", "sample_role": "Site Reliability Operations Commander"},
            {"field": "Esports & Human-Machine Interfaces", "majors": "Human-Computer Interaction (HCI)", "sample_role": "Next-Gen Interface Systems Designer"}
        ]
    },
    "lexical_polymath": {
        "title": "Lexical Polymath",
        "badge": "📚",
        "tagline": "High verbal retrieval velocity, vocabulary breadth, and typing precision.",
        "domains": ["Verbal Processing", "Processing Speed", "Working Memory"],
        "careers": [
            {"field": "Computational Linguistics & NLP", "majors": "Linguistics & Computer Science", "sample_role": "Large Language Model Prompt & Evaluator"},
            {"field": "Technical Communications & Law", "majors": "Science, Technology & Society (STS)", "sample_role": "Tech Patent Strategist & Policy Lead"},
            {"field": "Bioinformatics & Genomic Sequences", "majors": "Computational Biology", "sample_role": "Genomic Sequence Analyst"}
        ]
    },
    "computational_polymath": {
        "title": "Computational Polymath",
        "badge": "🌟",
        "tagline": "Balanced excellence across quantitative, spatial, strategic, and motor disciplines.",
        "domains": ["All Cognitive Domains"],
        "careers": [
            {"field": "Advanced Systems Engineering", "majors": "EECS / Physics", "sample_role": "Principal Systems Architect"},
            {"field": "Cognitive Neuroscience & AI", "majors": "Brain & Cognitive Sciences (Course 9)", "sample_role": "Neural-Interface Computational Scientist"},
            {"field": "Space Systems Engineering", "majors": "Aeronautics & Astronautics (Course 16)", "sample_role": "Interplanetary Mission Systems Engineer"}
        ]
    },
    "emerging_scholar": {
        "title": "Emerging Talent",
        "badge": "🌱",
        "tagline": "Active exploration phase with rapidly developing cognitive baseline.",
        "domains": ["Foundational Growth"],
        "careers": [
            {"field": "STEM Explorations", "majors": "General Engineering / Applied Sciences", "sample_role": "Research Lab Junior Fellow"},
            {"field": "Software Engineering Fundamentals", "majors": "Computer Science", "sample_role": "Junior Software Engineer"}
        ]
    },
    "visuospatial_creator": {
        "title": "Visuospatial Creator",
        "badge": "🎨",
        "tagline": "Exceptional visuomotor precision, spatial symmetry mastery, and creative visual synthesis.",
        "domains": ["Visuomotor Precision", "3D Spatial Rotation", "Working Memory"],
        "careers": [
            {"field": "Industrial Design & Architecture", "majors": "Architecture / Industrial Design", "sample_role": "Computational Spatial Architect"},
            {"field": "Computer Graphics & Interactive Media", "majors": "Computer Science & Visual Arts", "sample_role": "Interactive Rendering & UI Engineer"},
            {"field": "Biomedical & Precision Engineering", "majors": "Biomedical / Mechanical Design", "sample_role": "CAD & Prosthetics Systems Designer"}
        ]
    },
    "executive_systems_analyst": {
        "title": "Executive Systems Analyst",
        "badge": "🔐",
        "tagline": "Superior Stroop cognitive inhibition, Boolean gate deduction, and cryptographic pattern decoding.",
        "domains": ["Executive Attention", "Boolean Logic", "Cryptanalysis"],
        "careers": [
            {"field": "Cryptography & Cyber Defense", "majors": "Applied Mathematics / Cybersecurity", "sample_role": "Applied Cryptographic Protocol Engineer"},
            {"field": "Digital Silicon & Hardware Logic", "majors": "Electrical & Computer Engineering", "sample_role": "FPGA & VLSI Logic Architect"},
            {"field": "Cognitive Neuroscience", "majors": "Neuroscience & Data Science", "sample_role": "Executive Function & Attention Researcher"}
        ]
    }
}

def _clamp(val, low=0.0, high=100.0):
    return max(low, min(high, float(val)))

def _percentile_approx(score_0_to_100):
    """Sigmoid-based percentile approximation centered around 50."""
    if score_0_to_100 <= 0:
        return 5.0
    x = (score_0_to_100 - 50.0) / 18.0
    sig = 1.0 / (1.0 + math.exp(-x))
    return round(_clamp(sig * 100.0, 1.0, 99.9), 1)


_institutional_cache = None
_institutional_cache_time = 0.0
_user_profile_cache = {}

def invalidate_profile_cache(user_id=None):
    global _institutional_cache, _institutional_cache_time, _user_profile_cache
    if user_id is None:
        _institutional_cache = None
        _institutional_cache_time = 0.0
        _user_profile_cache.clear()
    else:
        _user_profile_cache.pop(user_id, None)
        _institutional_cache = None

def compute_institutional_profile():
    """
    Synthesizes campus-wide aggregated cognitive metrics into an institutional benchmark profile.
    Used for public preview, guest analytics, and comparative student baselines.
    """
    global _institutional_cache, _institutional_cache_time
    now = time.time()
    if _institutional_cache is not None and (now - _institutional_cache_time) < 60.0:
        return _institutional_cache
    # 1. Campus Typing
    scores = db_fetchall("SELECT wpm, accuracy, net_wpm FROM scores ORDER BY created_at DESC LIMIT 200")
    if scores:
        best_wpm = max(s[0] or 0 for s in scores)
        avg_wpm = sum(s[0] or 0 for s in scores) / len(scores)
        best_net = max(s[2] or s[0] or 0 for s in scores)
        avg_acc = sum(s[1] or 100 for s in scores) / len(scores)
        motor_speed_raw = (best_wpm * 0.45 + avg_wpm * 0.25 + best_net * 0.30)
        motor_score = _clamp((motor_speed_raw / 120.0) * 100.0)
        precision_score = _clamp(avg_acc)
    else:
        best_wpm, avg_wpm, best_net, avg_acc = 78.5, 64.2, 72.0, 96.5
        motor_score, precision_score = 65.0, 88.0

    # 2. Campus Math
    math_rows = db_fetchall("SELECT score FROM math_sprints ORDER BY created_at DESC LIMIT 100")
    if math_rows:
        math_best = max(m[0] or 0 for m in math_rows)
        math_avg = sum(m[0] or 0 for m in math_rows) / len(math_rows)
        quantitative_score = _clamp((math_best * 0.65 + math_avg * 0.35) / 1.2)
    else:
        math_best, quantitative_score = 54, 58.0

    # 3. Campus Memory
    mem_rows = db_fetchall("SELECT level_reached, max_pattern_length FROM memory_tests ORDER BY created_at DESC LIMIT 100")
    if mem_rows:
        mem_best_lvl = max(m[0] or 0 for m in mem_rows)
        mem_best_len = max(m[1] or 0 for m in mem_rows)
        memory_score = _clamp((mem_best_lvl * 5.0 + mem_best_len * 3.5))
    else:
        mem_best_lvl, memory_score = 9, 62.0

    # 4. Campus Reaction
    react_rows = db_fetchall("SELECT best_ms FROM reaction_tests WHERE best_ms > 50 ORDER BY created_at DESC LIMIT 100")
    if react_rows:
        react_best = min(r[0] for r in react_rows if r[0])
        reaction_score = _clamp(((380.0 - react_best) / 220.0) * 100.0)
    else:
        react_best, reaction_score = 215, 75.0

    # 5. Spatial Logic
    pattern_rows = db_fetchall("SELECT puzzles_solved FROM pattern_tests ORDER BY created_at DESC LIMIT 100")
    if pattern_rows:
        pattern_best = max(p[0] or 0 for p in pattern_rows)
        logic_score = _clamp((pattern_best / 18.0) * 100.0)
    else:
        pattern_best, logic_score = 14, 70.0

    # 6. Strategic Reasoning
    chess_rows = db_fetchall("SELECT rating FROM user_ratings WHERE game_type='chess' ORDER BY rating DESC LIMIT 100")
    if chess_rows:
        chess_max = max(c[0] or 1200 for c in chess_rows)
        chess_score = _clamp(((chess_max - 800) / 1000.0) * 100.0)
    else:
        chess_max, chess_score = 1450, 65.0

    # 7. Verbal Fluency
    word_rows = db_fetchall("SELECT score FROM word_blitz_scores ORDER BY created_at DESC LIMIT 100")
    if word_rows:
        word_best = max(w[0] or 0 for w in word_rows)
        verbal_score = _clamp((word_best / 500.0) * 100.0)
    else:
        word_best, verbal_score = 380, 68.0

    domains = [
        {"name": "Processing Speed & Cadence", "icon": "⚡", "score": round(motor_score, 1), "percentile": _percentile_approx(motor_score), "metric_label": f"{round(avg_wpm, 1)} Avg WPM"},
        {"name": "Quantitative Agility", "icon": "🧮", "score": round(quantitative_score, 1), "percentile": _percentile_approx(quantitative_score), "metric_label": f"{math_best} Math Pts"},
        {"name": "Working Memory & Span", "icon": "🧠", "score": round(memory_score, 1), "percentile": _percentile_approx(memory_score), "metric_label": f"Lvl {mem_best_lvl} Span"},
        {"name": "Perceptual Reflexes", "icon": "⏱️", "score": round(reaction_score, 1), "percentile": _percentile_approx(reaction_score), "metric_label": f"{react_best}ms Latency"},
        {"name": "Inductive Logic & Patterns", "icon": "🧩", "score": round(logic_score, 1), "percentile": _percentile_approx(logic_score), "metric_label": f"{pattern_best} Solved"},
        {"name": "Strategic Foresight (ELO)", "icon": "♟️", "score": round(chess_score, 1), "percentile": _percentile_approx(chess_score), "metric_label": f"{chess_max} ELO"},
        {"name": "Verbal Processing & Lexical", "icon": "📚", "score": round(verbal_score, 1), "percentile": _percentile_approx(verbal_score), "metric_label": f"{word_best} Word Pts"}
    ]

    avg_raw_score = sum(d["score"] for d in domains) / len(domains)
    lti = int(round(200.0 + (avg_raw_score / 100.0) * 800.0))
    overall_percentile = _percentile_approx(avg_raw_score)

    archetype_info = {
        "title": "Campus Benchmark Cohort",
        "badge": "🏛️",
        "tagline": "Aggregated cross-disciplinary institutional performance across all student stations.",
        "domains": ["Campus-Wide Averages"],
        "careers": [
            {"field": "Academic Innovation & STEM Pathways", "majors": "STEM & Humanities Interdisciplinary", "sample_role": "Institutional Cohort Baseline"}
        ]
    }

    # 8. Specialized Multi-Talent Spectrum (Institutional)
    def _max_arena_pts(arena_key, default_pts=0):
        try:
            rows = db_fetchall("SELECT score_points FROM student_activity_history WHERE arena_type=? ORDER BY score_points DESC LIMIT 50", (arena_key,))
            return max((r[0] or 0) for r in rows) if rows else default_pts
        except Exception:
            return default_pts

    try:
        draw_rows = db_fetchall("SELECT score, accuracy FROM drawing_submissions ORDER BY score DESC LIMIT 50")
        draw_best = max((d[0] or 0) for d in draw_rows) if draw_rows else 76
    except Exception:
        draw_best = 76

    specialized_talents = [
        {"id": "drawing", "name": "Visuomotor Drawing & Art", "icon": "🎨", "score": round(_clamp(draw_best), 1), "metric_label": f"{draw_best}% Precision", "arena_url": "/drawing", "arena_label": "Open NeuroCanvas"},
        {"id": "neurofocus", "name": "Executive Stroop Control", "icon": "🎯", "score": round(_clamp((_max_arena_pts('neurofocus', 400) / 600.0) * 100.0), 1), "metric_label": f"{_max_arena_pts('neurofocus', 400)} Focus Pts", "arena_url": "/neurofocus", "arena_label": "Train NeuroFocus"},
        {"id": "logic_gate", "name": "Boolean Logic Circuits", "icon": "🔌", "score": round(_clamp((_max_arena_pts('logic_gate', 360) / 500.0) * 100.0), 1), "metric_label": f"{_max_arena_pts('logic_gate', 360)} Logic Pts", "arena_url": "/logic_gate", "arena_label": "Enter LogicGate"},
        {"id": "cipher_quest", "name": "Cryptography & Ciphers", "icon": "🔐", "score": round(_clamp((_max_arena_pts('cipher_quest', 350) / 500.0) * 100.0), 1), "metric_label": f"{_max_arena_pts('cipher_quest', 350)} Cipher Pts", "arena_url": "/cipher_quest", "arena_label": "Crack CipherQuest"},
        {"id": "spatial_rotation", "name": "3D Spatial Mental Rotation", "icon": "🧊", "score": round(_clamp((_max_arena_pts('spatial_rotation', 350) / 500.0) * 100.0), 1), "metric_label": f"{_max_arena_pts('spatial_rotation', 350)} Spatial Pts", "arena_url": "/spatial_rotation", "arena_label": "Launch 3D Arena"},
        {"id": "neurobeat", "name": "Acoustic Pitch Memory", "icon": "🎵", "score": round(_clamp((_max_arena_pts('neurobeat', 360) / 540.0) * 100.0), 1), "metric_label": f"{_max_arena_pts('neurobeat', 360)} Beat Pts", "arena_url": "/neurobeat", "arena_label": "Play NeuroBeat"},
        {"id": "geo_quest", "name": "African & Global GeoQuest", "icon": "🌍", "score": round(_clamp((_max_arena_pts('geo_quest', 350) / 500.0) * 100.0), 1), "metric_label": f"{_max_arena_pts('geo_quest', 350)} Geo Pts", "arena_url": "/geo_quest", "arena_label": "Explore GeoQuest"},
        {"id": "chronologix", "name": "Chronological Synthesis", "icon": "⏳", "score": round(_clamp((_max_arena_pts('chronologix', 300) / 400.0) * 100.0), 1), "metric_label": f"{_max_arena_pts('chronologix', 300)} Chrono Pts", "arena_url": "/chronologix", "arena_label": "Play ChronoLogix"},
    ]

    _institutional_cache = {
        "user_id": None,
        "username": "campus_benchmark",
        "fullname": "Campus Benchmark Cohort",
        "level": 5,
        "xp": 5000,
        "streak": 14,
        "member_since": "2026-01-01",
        "lti": lti,
        "overall_percentile": overall_percentile,
        "domains": domains,
        "specialized_talents": specialized_talents,
        "radar_labels": [d["name"].split("&")[0].strip() for d in domains],
        "radar_values": [d["score"] for d in domains],
        "archetype": archetype_info,
        "top_strengths": domains[:3],
        "adaptive_drills": [],
        "dossier_hash": "CAMPUS-COHORT-LTI",
        "generated_date": datetime.utcnow().strftime("%B %d, %Y")
    }
    _institutional_cache_time = now
    return _institutional_cache

def compute_cognitive_profile(user_id):
    """
    Synthesizes all games and drills into a standardized cognitive profile.
    Returns a dict with domains, percentile scores, LTI, archetype, career paths, and adaptive drills.
    """
    if user_id is None:
        return compute_institutional_profile()

    now = time.time()
    cached = _user_profile_cache.get(user_id)
    if cached and (now - cached["timestamp"]) < 30.0:
        return cached["data"]

    user_row = db_fetchone("SELECT id, username, fullname, level, xp, streak, created_at FROM users WHERE id=?", (user_id,))
    if not user_row:
        return None

    # 1. Processing Speed & Motor Cadence (Typing)
    scores = db_fetchall("SELECT wpm, accuracy, net_wpm FROM scores WHERE user_id=? ORDER BY created_at DESC LIMIT 50", (user_id,))
    if scores:
        best_wpm = max(s[0] or 0 for s in scores)
        avg_wpm = sum(s[0] or 0 for s in scores) / len(scores)
        best_net = max(s[2] or s[0] or 0 for s in scores)
        avg_acc = sum(s[1] or 100 for s in scores) / len(scores)
        # Scaled: 100 WPM = 85 pts, 130 WPM = 100 pts
        motor_speed_raw = (best_wpm * 0.45 + avg_wpm * 0.25 + best_net * 0.30)
        motor_score = _clamp((motor_speed_raw / 120.0) * 100.0)
        precision_score = _clamp(avg_acc)
    else:
        best_wpm, avg_wpm, best_net, avg_acc = 0, 0, 0, 100
        motor_score, precision_score = 15.0, 50.0

    # 2. Quantitative Agility (Math Sprint)
    math_rows = db_fetchall("SELECT score, correct, total FROM math_sprints WHERE user_id=? ORDER BY created_at DESC LIMIT 20", (user_id,))
    if math_rows:
        math_best = max(m[0] or 0 for m in math_rows)
        math_avg = sum(m[0] or 0 for m in math_rows) / len(math_rows)
        # Score 120+ in 60s math sprint is exceptional
        quantitative_score = _clamp((math_best * 0.65 + math_avg * 0.35) / 1.2)
    else:
        math_best, quantitative_score = 0, 20.0

    # 3. Working Memory & Sequence Span (Memory Palace)
    mem_rows = db_fetchall("SELECT level_reached, max_pattern_length FROM memory_tests WHERE user_id=? ORDER BY created_at DESC LIMIT 20", (user_id,))
    if mem_rows:
        mem_best_lvl = max(m[0] or 0 for m in mem_rows)
        mem_best_len = max(m[1] or 0 for m in mem_rows)
        memory_score = _clamp((mem_best_lvl * 5.0 + mem_best_len * 3.5))
    else:
        mem_best_lvl, memory_score = 0, 20.0

    # 4. Perceptual Reflexes (Reaction Test)
    react_rows = db_fetchall("SELECT best_ms, avg_ms FROM reaction_tests WHERE user_id=? ORDER BY created_at DESC LIMIT 20", (user_id,))
    valid_reacts = [r[0] for r in react_rows if r and r[0] is not None and r[0] > 0]
    if valid_reacts:
        react_best = min(valid_reacts)
        if react_best < 50:
            react_best = 180
        reflex_score = _clamp(100.0 - ((react_best - 150.0) / 2.8))
    else:
        react_best, reflex_score = 350, 25.0

    # 5. Inductive Logic & Pattern Recognition (Pattern Tests)
    pattern_rows = db_fetchall("SELECT puzzles_solved, avg_time_ms FROM pattern_tests WHERE user_id=? ORDER BY created_at DESC LIMIT 20", (user_id,))
    if pattern_rows:
        pattern_best = max(p[0] or 0 for p in pattern_rows)
        pattern_score = _clamp(pattern_best * 10.0)
    else:
        pattern_best, pattern_score = 0, 20.0

    # 6. Strategic Foresight & Game Theory (Chess & Checkers)
    chess_rating = db_fetchone("SELECT rating, games_played FROM user_ratings WHERE user_id=? AND game_type='chess'", (user_id,))
    checkers_rating = db_fetchone("SELECT rating, games_played FROM user_ratings WHERE user_id=? AND game_type='checkers'", (user_id,))
    c_rat = chess_rating[0] if chess_rating else 1200
    chk_rat = checkers_rating[0] if checkers_rating else 1200
    strat_val = max(c_rat, chk_rat)
    strategic_score = _clamp(((strat_val - 800.0) / 1200.0) * 100.0)

    # 7. Verbal Processing & Lexical Fluency (Word Blitz)
    word_rows = db_fetchall("SELECT score FROM word_blitz_scores WHERE user_id=? ORDER BY created_at DESC LIMIT 20", (user_id,))
    if word_rows:
        word_best = max(w[0] or 0 for w in word_rows)
        verbal_score = _clamp((word_best / 30.0) * 80.0 + (precision_score * 0.2))
    else:
        word_best, verbal_score = 0, 25.0

    # 8. Specialized Arenas Integration (Drawing, NeuroFocus, LogicGate, CipherQuest, Spatial, NeuroBeat, GeoQuest, ChronoLogix)
    try:
        draw_rows = db_fetchall("SELECT score, accuracy, steadiness FROM drawing_submissions WHERE user_id=? ORDER BY created_at DESC LIMIT 20", (user_id,))
    except Exception:
        draw_rows = []
    if draw_rows:
        draw_best = max(d[0] or 0 for d in draw_rows)
        draw_avg_acc = sum(d[1] or 0 for d in draw_rows) / len(draw_rows)
        draw_score = _clamp(draw_best * 0.65 + draw_avg_acc * 0.35)
        motor_score = _clamp(max(motor_score, motor_score * 0.75 + draw_score * 0.25))
    else:
        draw_best, draw_score = 0, 18.0

    def _user_arena_stat(arena_key):
        try:
            r = db_fetchone(
                "SELECT MAX(score_points), COUNT(*) FROM student_activity_history WHERE user_id=? AND arena_type=?",
                (user_id, arena_key)
            )
            return (r[0] or 0, r[1] or 0) if r else (0, 0)
        except Exception:
            return (0, 0)

    nf_pts, nf_cnt = _user_arena_stat("neurofocus")
    lg_pts, lg_cnt = _user_arena_stat("logic_gate")
    cp_pts, cp_cnt = _user_arena_stat("cipher_quest")
    sp_pts, sp_cnt = _user_arena_stat("spatial_rotation")
    nb_pts, nb_cnt = _user_arena_stat("neurobeat")
    gq_pts, gq_cnt = _user_arena_stat("geo_quest")
    ch_pts, ch_cnt = _user_arena_stat("chronologix")

    nf_score = _clamp((nf_pts / 600.0) * 100.0) if nf_cnt else 20.0
    lg_score = _clamp((lg_pts / 500.0) * 100.0) if lg_cnt else 20.0
    cp_score = _clamp((cp_pts / 500.0) * 100.0) if cp_cnt else 20.0
    sp_score = _clamp((sp_pts / 500.0) * 100.0) if sp_cnt else 20.0
    nb_score = _clamp((nb_pts / 540.0) * 100.0) if nb_cnt else 20.0
    gq_score = _clamp((gq_pts / 500.0) * 100.0) if gq_cnt else 20.0
    ch_score = _clamp((ch_pts / 400.0) * 100.0) if ch_cnt else 20.0

    if nf_cnt:
        reflex_score = _clamp(max(reflex_score, reflex_score * 0.7 + nf_score * 0.3))
    if lg_cnt or cp_cnt or sp_cnt:
        inductive_boost = max(lg_score if lg_cnt else 0, cp_score if cp_cnt else 0, sp_score if sp_cnt else 0)
        pattern_score = _clamp(max(pattern_score, pattern_score * 0.6 + inductive_boost * 0.4))

    specialized_talents = [
        {"id": "drawing", "name": "Visuomotor Drawing & Art", "icon": "🎨", "score": round(draw_score, 1), "metric_label": f"{draw_best}% Precision" if draw_rows else "Not Calibrated", "arena_url": "/drawing", "arena_label": "Open NeuroCanvas"},
        {"id": "neurofocus", "name": "Executive Stroop Control", "icon": "🎯", "score": round(nf_score, 1), "metric_label": f"{nf_pts} Focus Pts" if nf_cnt else "Not Calibrated", "arena_url": "/neurofocus", "arena_label": "Train NeuroFocus"},
        {"id": "logic_gate", "name": "Boolean Logic Circuits", "icon": "🔌", "score": round(lg_score, 1), "metric_label": f"{lg_pts} Logic Pts" if lg_cnt else "Not Calibrated", "arena_url": "/logic_gate", "arena_label": "Enter LogicGate"},
        {"id": "cipher_quest", "name": "Cryptography & Ciphers", "icon": "🔐", "score": round(cp_score, 1), "metric_label": f"{cp_pts} Cipher Pts" if cp_cnt else "Not Calibrated", "arena_url": "/cipher_quest", "arena_label": "Crack CipherQuest"},
        {"id": "spatial_rotation", "name": "3D Spatial Mental Rotation", "icon": "🧊", "score": round(sp_score, 1), "metric_label": f"{sp_pts} Spatial Pts" if sp_cnt else "Not Calibrated", "arena_url": "/spatial_rotation", "arena_label": "Launch 3D Arena"},
        {"id": "neurobeat", "name": "Acoustic Pitch Memory", "icon": "🎵", "score": round(nb_score, 1), "metric_label": f"{nb_pts} Beat Pts" if nb_cnt else "Not Calibrated", "arena_url": "/neurobeat", "arena_label": "Play NeuroBeat"},
        {"id": "geo_quest", "name": "African & Global GeoQuest", "icon": "🌍", "score": round(gq_score, 1), "metric_label": f"{gq_pts} Geo Pts" if gq_cnt else "Not Calibrated", "arena_url": "/geo_quest", "arena_label": "Explore GeoQuest"},
        {"id": "chronologix", "name": "Chronological Synthesis", "icon": "⏳", "score": round(ch_score, 1), "metric_label": f"{ch_pts} Chrono Pts" if ch_cnt else "Not Calibrated", "arena_url": "/chronologix", "arena_label": "Play ChronoLogix"},
    ]

    domains = [
        {
            "id": "motor",
            "name": "Processing Speed & Cadence",
            "score": round(motor_score, 1),
            "percentile": _percentile_approx(motor_score),
            "metric_label": f"{round(best_wpm, 1)} WPM Best",
            "icon": "⚡"
        },
        {
            "id": "quantitative",
            "name": "Quantitative Agility",
            "score": round(quantitative_score, 1),
            "percentile": _percentile_approx(quantitative_score),
            "metric_label": f"{math_best} pts (Math Sprint)",
            "icon": "➗"
        },
        {
            "id": "memory",
            "name": "Working Memory Span",
            "score": round(memory_score, 1),
            "percentile": _percentile_approx(memory_score),
            "metric_label": f"Lvl {mem_best_lvl} Sequence",
            "icon": "🧠"
        },
        {
            "id": "reflexes",
            "name": "Perceptual Reflexes",
            "score": round(reflex_score, 1),
            "percentile": _percentile_approx(reflex_score),
            "metric_label": f"{react_best}ms Latency",
            "icon": "🎯"
        },
        {
            "id": "inductive",
            "name": "Inductive Pattern Logic",
            "score": round(pattern_score, 1),
            "percentile": _percentile_approx(pattern_score),
            "metric_label": f"{pattern_best} Puzzles Solved",
            "icon": "🧩"
        },
        {
            "id": "strategic",
            "name": "Strategic Foresight",
            "score": round(strategic_score, 1),
            "percentile": _percentile_approx(strategic_score),
            "metric_label": f"{strat_val} Peak ELO",
            "icon": "♟️"
        },
        {
            "id": "verbal",
            "name": "Lexical Processing",
            "score": round(verbal_score, 1),
            "percentile": _percentile_approx(verbal_score),
            "metric_label": f"{word_best} Word Blitz",
            "icon": "📖"
        }
    ]

    avg_domain_score = sum(d["score"] for d in domains) / len(domains)
    lti = int(round(200.0 + (avg_domain_score / 100.0) * 800.0))
    overall_percentile = _percentile_approx(avg_domain_score)

    top_domains = sorted(domains, key=lambda x: x["score"], reverse=True)
    top1 = top_domains[0]
    top2 = top_domains[1]

    high_count = sum(1 for d in domains if d["score"] >= 65.0)
    if high_count >= 4:
        archetype_key = "computational_polymath"
    elif draw_rows and draw_score >= 78 and (sp_score >= 70 or draw_score >= avg_domain_score + 15):
        archetype_key = "visuospatial_creator"
    elif (nf_cnt or lg_cnt or cp_cnt) and ((nf_score + lg_score + cp_score) / 3.0) >= 72:
        archetype_key = "executive_systems_analyst"
    elif top1["id"] in ("quantitative", "inductive") and top2["id"] in ("quantitative", "inductive", "strategic"):
        archetype_key = "algorithmic_architect"
    elif top1["id"] in ("strategic", "memory") and top2["id"] in ("strategic", "memory", "inductive"):
        archetype_key = "strategic_grandmaster"
    elif top1["id"] in ("reflexes", "motor"):
        archetype_key = "rapid_response_operator"
    elif top1["id"] in ("verbal", "motor") and verbal_score >= 50:
        archetype_key = "lexical_polymath"
    elif avg_domain_score < 35:
        archetype_key = "emerging_scholar"
    else:
        archetype_key = "algorithmic_architect"

    archetype_info = COGNITIVE_ARCHETYPES[archetype_key]

    lowest_domain = sorted(domains, key=lambda x: x["score"])[0]
    adaptive_drills = []
    if lowest_domain["id"] == "quantitative":
        adaptive_drills.append({
            "title": "Rapid Mental Arithmetic Sprint",
            "reason": f"Quantitative agility is currently at {lowest_domain['percentile']}th percentile.",
            "prescription": "Play 3 sessions of Math Sprint daily (60s speed drills) to improve automatic number retrieval.",
            "action_url": "/games/math",
            "action_label": "Start Math Sprint"
        })
    elif lowest_domain["id"] == "reflexes":
        adaptive_drills.append({
            "title": "Visual Stimulus Reaction Drills",
            "reason": f"Reaction latency averages {react_best}ms ({lowest_domain['percentile']}th percentile).",
            "prescription": "Perform 5 reaction test rounds before typing races to calibrate neural alertness.",
            "action_url": "/games/reaction",
            "action_label": "Test Reflexes"
        })
    elif lowest_domain["id"] == "memory":
        adaptive_drills.append({
            "title": "Sequence Expansion in Memory Palace",
            "reason": f"Working memory span is currently at {lowest_domain['percentile']}th percentile.",
            "prescription": f"Push past Level {mem_best_lvl} by chunking colors/patterns into pairs of two.",
            "action_url": "/games/memory",
            "action_label": "Enter Memory Palace"
        })
    elif lowest_domain["id"] == "strategic":
        adaptive_drills.append({
            "title": "Tactical Endgame Practice in Chess Arena",
            "reason": f"Strategic ELO is currently {strat_val}.",
            "prescription": "Play 2 rated matches against the Grandmaster Bot to develop positional depth.",
            "action_url": "/competitions",
            "action_label": "Challenge Chess Arena"
        })
    elif lowest_domain["id"] == "inductive":
        adaptive_drills.append({
            "title": "Visual Pattern Induction",
            "reason": f"Pattern logic solved count is {pattern_best}.",
            "prescription": "Solve 5 pattern matrices to train rule identification and abstract matrix deduction.",
            "action_url": "/games/pattern",
            "action_label": "Solve Patterns"
        })
    else:
        adaptive_drills.append({
            "title": "Cadence & Precision Typing Drills",
            "reason": f"Motor cadence is currently at {round(best_wpm, 1)} WPM.",
            "prescription": "Practice Code & Science passages to eliminate error spikes on symbols and syntax.",
            "action_url": "/typing?category=code",
            "action_label": "Practice Code Typing"
        })

    # Keyboard Heatmap Weakness Drill
    kb_rows = db_fetchall("SELECT error_map FROM scores WHERE user_id=? AND error_map IS NOT NULL ORDER BY created_at DESC LIMIT 20", (user_id,))
    kb_errors = {}
    for r in kb_rows:
        try:
            em = __import__("json").loads(r[0])
            for k, v in em.items():
                kb_errors[k] = kb_errors.get(k, 0) + v
        except Exception:
            pass
    if kb_errors:
        worst_keys = sorted(kb_errors.items(), key=lambda x: x[1], reverse=True)[:3]
        key_list_str = ", ".join(f"'{k}' ({cnt} miss)" for k, cnt in worst_keys)
        adaptive_drills.append({
            "title": "Targeted Finger Stroke Remediation",
            "reason": f"High error frequency detected on keycaps: {key_list_str}.",
            "prescription": "Focus on deliberate finger placement and rhythm rather than raw burst speed.",
            "action_url": "/analytics",
            "action_label": "View Error Heatmap"
        })

    # Specialized Talent Drill Recommendation
    lowest_spec = sorted(specialized_talents, key=lambda x: x["score"])[0]
    adaptive_drills.append({
        "title": f"Explore {lowest_spec['name']}",
        "reason": f"Specialized talent status: {lowest_spec['metric_label']}.",
        "prescription": f"Complete a calibrated round in {lowest_spec['name']} to unlock hidden cognitive strengths and earn XP.",
        "action_url": lowest_spec["arena_url"],
        "action_label": lowest_spec["arena_label"]
    })

    raw_hash_data = f"{user_id}:{user_row[1]}:{lti}:{overall_percentile}:{datetime.utcnow().strftime('%Y-%m-%d')}"
    dossier_hash = hashlib.sha256(raw_hash_data.encode()).hexdigest()[:16].upper()

    if len(_user_profile_cache) > 500:
        _user_profile_cache.clear()

    profile_result = {
        "user_id": user_id,
        "username": user_row[1],
        "fullname": user_row[2],
        "level": user_row[3] or 1,
        "xp": user_row[4] or 0,
        "streak": user_row[5] or 0,
        "member_since": user_row[6],
        "lti": lti,
        "overall_percentile": overall_percentile,
        "domains": domains,
        "specialized_talents": specialized_talents,
        "radar_labels": [d["name"].split("&")[0].strip() for d in domains],
        "radar_values": [d["score"] for d in domains],
        "archetype": archetype_info,
        "top_strengths": top_domains[:3],
        "adaptive_drills": adaptive_drills,
        "dossier_hash": dossier_hash,
        "generated_date": datetime.utcnow().strftime("%B %d, %Y")
    }
    _user_profile_cache[user_id] = {"timestamp": now, "data": profile_result}
    return profile_result
