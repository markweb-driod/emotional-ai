"""Seed data generator for verified crisis resources and default accounts.
"""

from sqlalchemy.orm import Session
from app.db.models import User, CrisisResource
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


def seed_database(db: Session):
    """Populates default admin, demo user, and verified crisis resources if not already present."""
    # Seed Admin
    admin_user = db.query(User).filter(User.email == "admin@emotional-ai.org").first()
    if not admin_user:
        admin = User(
            email="admin@emotional-ai.org",
            password_hash=hash_password("AdminPass123!"),
            full_name="Lead Clinical Administrator",
            role="admin",
            is_active=True
        )
        db.add(admin)
        print("[*] Created default admin account: admin@emotional-ai.org / AdminPass123!")

    # Seed Demo User
    demo_user = db.query(User).filter(User.email == "demo@emotional-ai.org").first()
    if not demo_user:
        demo = User(
            email="demo@emotional-ai.org",
            password_hash=hash_password("DemoUser123!"),
            full_name="Alex Johnson",
            role="user",
            is_active=True
        )
        db.add(demo)
        print("[*] Created default demo user account: demo@emotional-ai.org / DemoUser123!")

    # Seed Crisis Resources
    existing_resources = db.query(CrisisResource).count()
    if existing_resources == 0:
        for res_data in INITIAL_RESOURCES:
            resource = CrisisResource(**res_data)
            db.add(resource)
        print(f"[*] Seeded {len(INITIAL_RESOURCES)} verified crisis resources.")

    db.commit()
