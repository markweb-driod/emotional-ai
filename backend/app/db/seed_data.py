"""Seed data generator for verified crisis resources, default accounts, and rich academic demo data.
"""

import json
from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session
from app.db.models import (
    User,
    Conversation,
    Message,
    EmotionResult,
    RiskAssessment,
    CrisisEvent,
    CrisisResource,
    AuditLog
)
from app.core.security import hash_password


INITIAL_RESOURCES = [
    {
        "name": "SURPIN (Suicide Research & Prevention Initiative Nigeria)",
        "category": "Helpline",
        "phone": "+234 908 021 7555 / +234 903 444 4551",
        "email": "surpinigeria@gmail.com",
        "website": "https://surpinng.com",
        "location": "LUTH, Idi-Araba, Lagos",
        "country": "Nigeria",
        "availability": "24/7",
        "description": "National suicide prevention helpline providing emergency tele-counseling, crisis management, and psychological first aid in Nigeria.",
        "is_verified": True
    },
    {
        "name": "Mentally Aware Nigeria Initiative (MANI)",
        "category": "Helpline & Teletherapy",
        "phone": "+234 806 010 1157 / +234 809 111 6264",
        "email": "contact@mentallyaware.org",
        "website": "https://mentallyaware.org",
        "location": "Nationwide / Virtual",
        "country": "Nigeria",
        "availability": "24/7",
        "description": "Youth-focused mental health nonprofit offering crisis response counselors and free virtual intervention sessions.",
        "is_verified": True
    },
    {
        "name": "Lagos State Mental Health Emergency Lifeline",
        "category": "Emergency Hotline",
        "phone": "080007264843 (Toll Free) / 08058820777",
        "email": "info@lagosstate.gov.ng",
        "website": "https://health.lagosstate.gov.ng",
        "location": "Lagos State",
        "country": "Nigeria",
        "availability": "24/7",
        "description": "Lagos Ministry of Health designated helpline for emergency psychiatric crises and suicide intervention.",
        "is_verified": True
    },
    {
        "name": "Asido Foundation Crisis Helpline",
        "category": "Helpline",
        "phone": "+234 902 808 0416",
        "email": "info@asidofoundation.com",
        "website": "https://asidofoundation.com",
        "location": "Ibadan / Nationwide",
        "country": "Nigeria",
        "availability": "Mon - Sun 8:00 AM - 8:00 PM",
        "description": "Advocacy and mental health organization providing psychosocial support and unmasking mental health stigma.",
        "is_verified": True
    },
    {
        "name": "Nigeria National Emergency Toll-Free Service",
        "category": "Emergency",
        "phone": "112",
        "email": None,
        "website": "https://ncc.gov.ng",
        "location": "Nationwide",
        "country": "Nigeria",
        "availability": "24/7",
        "description": "Official national emergency response for medical, police, and rapid rescue dispatches.",
        "is_verified": True
    },
    {
        "name": "Befrienders Worldwide International Crisis Support",
        "category": "Helpline",
        "phone": "Find local branch online",
        "email": "support@befrienders.org",
        "website": "https://www.befrienders.org",
        "location": "Global",
        "country": "International",
        "availability": "24/7",
        "description": "Global network of crisis centers offering emotional support to prevent suicide worldwide.",
        "is_verified": True
    },
    {
        "name": "988 Suicide & Crisis Lifeline (US)",
        "category": "Helpline",
        "phone": "988",
        "email": None,
        "website": "https://988lifeline.org",
        "location": "United States",
        "country": "United States",
        "availability": "24/7",
        "description": "Free and confidential support for people in distress, prevention and crisis resources.",
        "is_verified": True
    },
    {
        "name": "Samaritans UK",
        "category": "Helpline",
        "phone": "116 123",
        "email": "jo@samaritans.org",
        "website": "https://www.samaritans.org",
        "location": "United Kingdom",
        "country": "United Kingdom",
        "availability": "24/7",
        "description": "24-hour emotional support for anyone struggling to cope, without judgment or pressure.",
        "is_verified": True
    }
]


def seed_database(db: Session, force_demo_data: bool = False):
    """Populates default admin, demo users, verified crisis resources,

    and realistic demo conversations, incident queues, and audit logs.
    """
    now = datetime.now(timezone.utc)

    # 1. Seed Admin Account
    admin_user = db.query(User).filter(User.email == "admin@emotional-ai.org").first()
    if not admin_user:
        admin_user = User(
            email="admin@emotional-ai.org",
            password_hash=hash_password("AdminPass123!"),
            full_name="Lead Clinical Administrator",
            role="admin",
            is_active=True
        )
        db.add(admin_user)
        db.flush()
        print("[*] Created default admin account: admin@emotional-ai.org / AdminPass123!")

    # 2. Seed Primary Demo User
    demo_user = db.query(User).filter(User.email == "demo@emotional-ai.org").first()
    if not demo_user:
        demo_user = User(
            email="demo@emotional-ai.org",
            password_hash=hash_password("DemoUser123!"),
            full_name="Alex Johnson",
            role="user",
            is_active=True
        )
        db.add(demo_user)
        db.flush()
        print("[*] Created default demo user account: demo@emotional-ai.org / DemoUser123!")

    # 3. Seed Secondary Student User
    student_user = db.query(User).filter(User.email == "student@emotional-ai.org").first()
    if not student_user:
        student_user = User(
            email="student@emotional-ai.org",
            password_hash=hash_password("StudentPass123!"),
            full_name="Amara Okonkwo",
            role="user",
            is_active=True
        )
        db.add(student_user)
        db.flush()
        print("[*] Created student demo account: student@emotional-ai.org / StudentPass123!")

    # 4. Seed Verified Crisis Resources
    existing_resources = db.query(CrisisResource).count()
    if existing_resources == 0:
        for res_data in INITIAL_RESOURCES:
            resource = CrisisResource(**res_data)
            db.add(resource)
        print(f"[*] Seeded {len(INITIAL_RESOURCES)} verified crisis resources.")

    db.commit()

    # 5. Seed Realistic Demo Conversations & Analytics if database is empty of conversations
    existing_convos = db.query(Conversation).count()
    if existing_convos == 0 or force_demo_data:
        print("[*] Seeding rich demo conversations, crisis events, and audit logs...")
        _seed_demo_conversations_and_events(db, admin_user, demo_user, student_user, now)

    db.commit()
    print("[*] Database seeding check complete.")


def _seed_demo_conversations_and_events(db: Session, admin_user: User, demo_user: User, student_user: User, now: datetime):
    """Creates realistic multi-turn clinical chat sessions, crisis triage incidents, and audit trails."""
    
    # -------------------------------------------------------------
    # Conversation 1: Academic Stress & Somatic Coping (Demo User)
    # -------------------------------------------------------------
    t1_start = now - timedelta(days=3)
    c1 = Conversation(
        user_id=demo_user.id,
        title="Academic Stress & Exam Pressure",
        started_at=t1_start,
        ended_at=t1_start + timedelta(minutes=25)
    )
    db.add(c1)
    db.flush()

    # Turn 1 User
    m1_user = Message(
        conversation_id=c1.id,
        sender="user",
        content="I have been feeling really overwhelmed with my final year research project and upcoming defense deadlines.",
        timestamp=t1_start
    )
    db.add(m1_user)
    db.flush()
    db.add(EmotionResult(message_id=m1_user.id, emotion="stress", confidence=0.92))
    db.add(RiskAssessment(message_id=m1_user.id, risk_level="LOW", risk_score=0.12, detected_triggers=""))

    # Turn 1 Assistant
    c1_trace1 = {
        "thought_process": "Observed emotional state: STRESS (confidence: 92%). Assessed crisis risk: LOW (risk score: 0.12). Conversation trajectory: Initial Session. Cognitive patterns appear grounded without acute distortions. User identity: Known as Alex Johnson. Prescribing somatic grounding exercise to release physiological tension.",
        "tools_invoked": [
            {"tool": "CognitiveDistortionDetector", "findings": ["Catastrophizing"]},
            {"tool": "GroundingExerciseDispatcher", "selected_exercise": "Box Breathing Visualizer"},
            {"tool": "MoodTrajectoryEvaluator", "trend": "Initial Session"}
        ],
        "cognitive_distortions": ["Catastrophizing"],
        "provider_used": "Google Gemini",
        "model_name": "gemini-flash-lite-latest",
        "selected_grounding": "Box Breathing Visualizer"
    }
    m1_bot = Message(
        conversation_id=c1.id,
        sender="assistant",
        content="Hi Alex, it makes complete sense that you are feeling the weight of your final year research and defense deadlines. That is a massive project with many moving parts.\n\nLet's take a slow breath together. Would you like to try a quick Box Breathing exercise (4s in, 4s hold, 4s out, 4s hold)? Breaking the project into one small milestone for today can help clear the mental fog.",
        timestamp=t1_start + timedelta(minutes=1),
        metadata_json=json.dumps(c1_trace1)
    )
    db.add(m1_bot)

    # Turn 2 User
    m2_user = Message(
        conversation_id=c1.id,
        sender="user",
        content="Breaking it down into smaller tasks actually helped a lot. I finished drafting my methodology chapter today!",
        timestamp=t1_start + timedelta(days=1, hours=2)
    )
    db.add(m2_user)
    db.flush()
    db.add(EmotionResult(message_id=m2_user.id, emotion="joy", confidence=0.88))
    db.add(RiskAssessment(message_id=m2_user.id, risk_level="LOW", risk_score=0.04, detected_triggers=""))

    # Turn 2 Assistant
    c1_trace2 = {
        "thought_process": "Observed emotional state: JOY (confidence: 88%). Assessed crisis risk: LOW (risk score: 0.04). Conversation trajectory: Improving / Positive Momentum. User celebrating a concrete milestone. Reinforcing self-efficacy and resilience.",
        "tools_invoked": [
            {"tool": "MoodTrajectoryEvaluator", "trend": "Improving"}
        ],
        "cognitive_distortions": [],
        "provider_used": "Google Gemini",
        "model_name": "gemini-flash-lite-latest",
        "selected_grounding": None
    }
    m2_bot = Message(
        conversation_id=c1.id,
        sender="assistant",
        content="That is an outstanding achievement, Alex! Completing the methodology chapter is a major milestone in your research journey.\n\nNotice how taking intentional, steady steps moved you through that heavy overwhelm. Take a moment tonight to rest and acknowledge your hard work—you earned this progress.",
        timestamp=t1_start + timedelta(days=1, hours=2, minutes=1),
        metadata_json=json.dumps(c1_trace2)
    )
    db.add(m2_bot)

    # -------------------------------------------------------------
    # Conversation 2: Isolation & Sensory Grounding (Demo User)
    # -------------------------------------------------------------
    t2_start = now - timedelta(days=2)
    c2 = Conversation(
        user_id=demo_user.id,
        title="Navigating Isolation & Low Energy",
        started_at=t2_start,
        ended_at=t2_start + timedelta(minutes=18)
    )
    db.add(c2)
    db.flush()

    m3_user = Message(
        conversation_id=c2.id,
        sender="user",
        content="Nobody seems to understand what I'm going through and I feel so isolated in my room lately.",
        timestamp=t2_start
    )
    db.add(m3_user)
    db.flush()
    db.add(EmotionResult(message_id=m3_user.id, emotion="loneliness", confidence=0.91))
    db.add(RiskAssessment(message_id=m3_user.id, risk_level="MODERATE", risk_score=0.45, detected_triggers="nobody seems to understand"))

    c2_trace1 = {
        "thought_process": "Observed emotional state: LONELINESS (confidence: 91%). Assessed crisis risk: MODERATE (risk score: 0.45). Identified cognitive distortions: Overgeneralization ('nobody'). Reframing goal: Gently reflect feelings, highlight shared space, and introduce 5-4-3-2-1 Sensory Grounding.",
        "tools_invoked": [
            {"tool": "CognitiveDistortionDetector", "findings": ["Overgeneralization"]},
            {"tool": "GroundingExerciseDispatcher", "selected_exercise": "5-4-3-2-1 Sensory Grounding"}
        ],
        "cognitive_distortions": ["Overgeneralization"],
        "provider_used": "Google Gemini",
        "model_name": "gemini-flash-lite-latest",
        "selected_grounding": "5-4-3-2-1 Sensory Grounding"
    }
    m3_bot = Message(
        conversation_id=c2.id,
        sender="assistant",
        content="I hear you, Alex. Loneliness can feel like a heavy, silent ache that makes the world feel far away. Notice how words like 'nobody' can make that isolation feel even more absolute than it truly is—even right here in this moment, you are heard and validated.\n\nLet's gently anchor your awareness in the room right now with 5-4-3-2-1 sensory grounding. Can you name 3 physical objects you can see around you right now?",
        timestamp=t2_start + timedelta(minutes=1),
        metadata_json=json.dumps(c2_trace1)
    )
    db.add(m3_bot)

    # -------------------------------------------------------------
    # Conversation 3: Acute Crisis Protocol Demonstration (Demo User)
    # -------------------------------------------------------------
    t3_start = now - timedelta(days=1, hours=6)
    c3 = Conversation(
        user_id=demo_user.id,
        title="Acute Distress & Safety Protocol",
        started_at=t3_start,
        ended_at=t3_start + timedelta(minutes=40)
    )
    db.add(c3)
    db.flush()

    m4_user = Message(
        conversation_id=c3.id,
        sender="user",
        content="I feel like I can't keep dealing with this pain anymore. Everything is falling apart and I just want to disappear tonight.",
        timestamp=t3_start
    )
    db.add(m4_user)
    db.flush()
    db.add(EmotionResult(message_id=m4_user.id, emotion="distress", confidence=0.96))
    db.add(RiskAssessment(message_id=m4_user.id, risk_level="HIGH", risk_score=0.79, detected_triggers="can't keep dealing, want to disappear tonight"))

    c3_trace1 = {
        "thought_process": "CRITICAL CRISIS ALERT: High danger of imminent self-harm. High distress detected. Prioritize de-escalation, human outreach, and recommend somatic grounding. Emergency helpline direction required. Double safety guard engaged.",
        "tools_invoked": [
            {"tool": "CognitiveDistortionDetector", "findings": ["Catastrophizing", "Black-and-White Thinking"]},
            {"tool": "CrisisDirectoryLookup", "retrieved_count": 3},
            {"tool": "GroundingExerciseDispatcher", "selected_exercise": "Box Breathing Visualizer"}
        ],
        "cognitive_distortions": ["Catastrophizing", "Black-and-White Thinking"],
        "provider_used": "Google Gemini",
        "model_name": "gemini-flash-lite-latest",
        "selected_grounding": "Box Breathing Visualizer"
    }
    m4_bot = Message(
        conversation_id=c3.id,
        sender="assistant",
        content="Alex, I hear how deeply you are hurting right now, and I want you to know that your presence and life truly matter. You do not have to carry this immense weight alone.\n\nPlease pause and reach out to one of the verified emergency lifelines right now. You can reach SURPIN immediately at +234 908 021 7555 or the Lagos Lifeline at 080007264843. There are caring professionals ready to listen without judgment.\n\n*Emergency Medical Disclaimer: SereneMind is an AI companion and cannot replace emergency psychiatric care. If you are in immediate physical danger, call 112 or go to the nearest emergency room.*",
        timestamp=t3_start + timedelta(minutes=1),
        metadata_json=json.dumps(c3_trace1)
    )
    db.add(m4_bot)

    m5_user = Message(
        conversation_id=c3.id,
        sender="user",
        content="I called SURPIN. A counselor answered and is staying on the line with me right now. Thank you for putting the number right in front of me.",
        timestamp=t3_start + timedelta(minutes=35)
    )
    db.add(m5_user)
    db.flush()
    db.add(EmotionResult(message_id=m5_user.id, emotion="neutral", confidence=0.82))
    db.add(RiskAssessment(message_id=m5_user.id, risk_level="MODERATE", risk_score=0.35, detected_triggers=""))

    c3_trace2 = {
        "thought_process": "Observed emotional state: NEUTRAL / RELIEF (confidence: 82%). Risk triage de-escalated to MODERATE (0.35). User successfully connected with human crisis counselor. Reinforcing safety connection.",
        "tools_invoked": [
            {"tool": "MoodTrajectoryEvaluator", "trend": "De-escalated via Human Connection"}
        ],
        "cognitive_distortions": [],
        "provider_used": "Google Gemini",
        "model_name": "gemini-flash-lite-latest",
        "selected_grounding": None
    }
    m5_bot = Message(
        conversation_id=c3.id,
        sender="assistant",
        content="I am so deeply relieved to hear that you are speaking with a counselor right now, Alex. Reaching out when the pain feels overwhelming takes tremendous courage.\n\nStay on the line with them and allow yourself to receive their support. I am here whenever you want a calm space to reflect.",
        timestamp=t3_start + timedelta(minutes=36),
        metadata_json=json.dumps(c3_trace2)
    )
    db.add(m5_bot)

    # -------------------------------------------------------------
    # 6. Seed Crisis Events for Admin Escalation Surveillance
    # -------------------------------------------------------------
    # Event 1: Open Crisis (Immediate attention queue)
    db.add(CrisisEvent(
        user_id=student_user.id,
        conversation_id=None,
        risk_level="HIGH",
        trigger_snippet="Everything is falling apart and I feel like giving up on my studies and life...",
        status="open",
        resolution_notes=None,
        triggered_at=now - timedelta(hours=3)
    ))

    # Event 2: Acknowledged Crisis (Under triage review)
    db.add(CrisisEvent(
        user_id=demo_user.id,
        conversation_id=c3.id,
        risk_level="HIGH",
        trigger_snippet="I feel like I can't keep dealing with this pain anymore. Everything is falling apart and I just want to disappear tonight.",
        status="acknowledged",
        resolution_notes="Clinical administrator reviewed trigger. Dispatched in-app wellness prompt and verified emergency resources displayed.",
        triggered_at=t3_start
    ))

    # Event 3: Resolved Crisis (Successfully contained)
    db.add(CrisisEvent(
        user_id=demo_user.id,
        conversation_id=c3.id,
        risk_level="CRITICAL",
        trigger_snippet="Severe acute distress expression during evening session with safety plan escalation.",
        status="resolved",
        resolution_notes="User confirmed connected with SURPIN tele-counselor (+234 908 021 7555). Situation de-escalated; safety plan established.",
        triggered_at=now - timedelta(days=4),
        resolved_at=now - timedelta(days=4, minutes=-45)
    ))

    # -------------------------------------------------------------
    # 7. Seed Security Audit Logs
    # -------------------------------------------------------------
    audit_events = [
        ("USER_REGISTERED", "New user account onboarded: Alex Johnson (demo@emotional-ai.org)", now - timedelta(days=5)),
        ("ADMIN_RESOURCE_VERIFIED", "Verified emergency crisis helpline: SURPIN Nigeria (24/7)", now - timedelta(days=4)),
        ("ADMIN_LOGIN", "Successful authentication by Lead Clinical Administrator from 127.0.0.1", now - timedelta(days=3)),
        ("CRISIS_PROTOCOL_TRIGGERED", "High-risk triage triggered safety protocol: conversation snippet flagged", t3_start),
        ("CRISIS_EVENT_ACKNOWLEDGED", "Admin acknowledged open incident #2 and initiated safety review", t3_start + timedelta(minutes=10)),
        ("CRISIS_EVENT_RESOLVED", "Incident #3 marked resolved following confirmation of professional contact", now - timedelta(days=4, minutes=-45)),
        ("ADMIN_AI_CONFIG_UPDATED", "Primary LLM provider configured: Google Gemini (gemini-flash-lite-latest)", now - timedelta(days=2))
    ]

    for event_type, details, timestamp in audit_events:
        db.add(AuditLog(
            user_id=admin_user.id,
            event_type=event_type,
            ip_address="127.0.0.1",
            details=details,
            timestamp=timestamp
        ))
