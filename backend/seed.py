from datetime import datetime, timedelta, timezone
from backend.database import SessionLocal, engine, Base
from backend.models import User, Space, Notice, UserRole, SpaceType, NoticeCategory
from backend.auth import get_password_hash

COLLEGE_NAME = "Fergusson College (Autonomous), Pune"

def seed_database(force_refresh=False):
    from backend.config import settings
    if settings.ENVIRONMENT == "production" or not settings.DEMO_SEED:
        raise RuntimeError("Demo seeding requires explicit DEMO_SEED=true in development")
    # Ensure tables exist
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    try:
        # Check if already seeded with Fergusson College data
        existing_fc_space = db.query(Space).filter(Space.college == COLLEGE_NAME).first()
        if existing_fc_space and not force_refresh:
            print("Database already contains Fergusson College Pune seed data.")
            return

        print("Seeding illustrative Fergusson College campus demo data...")

        if db.query(Space).first() or db.query(User).filter(User.username != "admin").first():
            raise RuntimeError("Refusing to overwrite an existing database; use a separate demo database")
        # Initialize empty demo database
        db.query(Notice).delete()
        db.query(User).filter(User.username != "admin").delete()
        db.query(Space).delete()
        db.commit()

        # 1. Create Fergusson College Pune Spaces
        spaces_data = [
            {
                "name": "Autonomous College Notices",
                "description": "Official circulars from Principal's Office, Academic Council, and the Autonomous Examination Cell (SEE / CIE assessments).",
                "type": SpaceType.COLLEGE
            },
            {
                "name": "Computer Science & IT Department",
                "description": "B.Sc. & M.Sc. Computer Science & Data Science timetables, Linux lab schedules, project submissions, and Tech-Fest 'Oasis'.",
                "type": SpaceType.DEPARTMENT
            },
            {
                "name": "Physics & Electronics Department",
                "description": "Department of Physics & Electronics practical batches, instrumentation workshops, and National Science Day symposiums.",
                "type": SpaceType.DEPARTMENT
            },
            {
                "name": "Chemistry & Biochemistry Department",
                "description": "Organic, Analytical, and Physical Chemistry laboratory practicals, safety rules, and M.Sc. project defense notices.",
                "type": SpaceType.DEPARTMENT
            },
            {
                "name": "Biotechnology & Life Sciences",
                "description": "Biotechnology, Microbiology, and Botany research reviews, molecular lab schedules, and botanical garden field excursions.",
                "type": SpaceType.DEPARTMENT
            },
            {
                "name": "Arts & Social Sciences (Kimaya)",
                "description": "Economics, English, Psychology, and Political Science department announcements, guest seminars, and literary sessions.",
                "type": SpaceType.DEPARTMENT
            },
            {
                "name": "Bai Jerbai Wadia Library & Resources",
                "description": "Historic Bai Jerbai Wadia Library book-bank allocations, INFLIBNET access, digital research archives, and night reading hall timings.",
                "type": SpaceType.ACADEMIC
            },
            {
                "name": "DES Hostels & FC Road Accommodation",
                "description": "Fergusson Boys & Girls Hostel circulars, mess committee updates, and verified PG/roommate listings across FC Road & Deccan Gymkhana.",
                "type": SpaceType.ACCOMMODATION
            },
            {
                "name": "Career Guidance & Placement Cell",
                "description": "Campus recruitment drives, internships in Pune IT Hubs (Hinjawadi Phase 1, Magarpatta), analytics jobs, and counseling.",
                "type": SpaceType.OPPORTUNITIES
            },
            {
                "name": "Fergusson Gymkhana & Sports",
                "description": "SPPU Inter-collegiate tournament selections, Fergusson ground cricket matches, basketball league, and annual sports week.",
                "type": SpaceType.EVENTS
            },
            {
                "name": "Cultural Festivals & Clubs (MuktaChhand / Astitva)",
                "description": "Annual college fest MuktaChhand, Astitva, Spandan, Rotaract club, dramatic club productions at Kimaya open-air theatre.",
                "type": SpaceType.EVENTS
            },
            {
                "name": "Campus Lost & Found (FC Road Gate 1)",
                "description": "Report misplaced identity cards, journals, smart cards, and belongings to Central Campus Security Gate 1 & 3 on FC Road.",
                "type": SpaceType.LOST_AND_FOUND
            },
        ]

        created_spaces = {}
        for s in spaces_data:
            space = Space(
                name=s["name"],
                description=s["description"],
                college=COLLEGE_NAME,
                type=s["type"],
                is_active=True
            )
            db.add(space)
            db.flush()
            created_spaces[s["name"]] = space.id

        # 2. Create or Update Super Admin User
        admin_user = db.query(User).filter(User.username == "admin").first()
        if admin_user:
            admin_user.full_name = "Office of the Principal (FC Pune)"
            admin_user.email = "principal@fergusson.edu"
            admin_user.office_location = "Main Heritage Administrative Building, 1st Floor"
            admin_user.bio = "Autonomous governance and university administrative channel for Fergusson College (Autonomous), Pune. Oversees official circulars and Academic Council directives."
            admin_user.space_id = None
        else:
            admin_user = User(
                username="admin",
                password_hash=get_password_hash("admin123"),
                role=UserRole.SUPER_ADMIN,
                space_id=None,
                is_active=True,
                full_name="Office of the Principal (FC Pune)",
                email="principal@fergusson.edu",
                office_location="Main Heritage Administrative Building, 1st Floor",
                bio="Autonomous governance and university administrative channel for Fergusson College (Autonomous), Pune. Oversees official circulars and Academic Council directives."
            )
            db.add(admin_user)
        db.flush()

        # 3. Create Space Managers with Real Fergusson College Faculty Profiles
        managers_data = [
            {
                "username": "cse_manager",
                "space_name": "Computer Science & IT Department",
                "full_name": "Prof. S. R. Kulkarni (Head, Dept of Computer Science)",
                "email": "cs.dept@fergusson.edu",
                "office_location": "Computer Science Building, 2nd Floor (Gauri Shankar Block)",
                "bio": "Coordinates B.Sc. (CS), M.Sc. (CS), and Data Science timetables, internal assessment schedules, software lab sessions, and annual Tech-Fest 'Oasis'. Office: Mon–Fri, 2:00 PM – 4:30 PM."
            },
            {
                "username": "physics_manager",
                "space_name": "Physics & Electronics Department",
                "full_name": "Dr. R. V. Deshmukh (Physics & Electronics Coordinator)",
                "email": "physics@fergusson.edu",
                "office_location": "C.V. Raman Physics Complex, Room 104",
                "bio": "In charge of undergraduate and postgraduate physics lab practicals, electronics project evaluations, and national science day exhibitions."
            },
            {
                "username": "chemistry_manager",
                "space_name": "Chemistry & Biochemistry Department",
                "full_name": "Dr. S. P. Joshi (Chemistry Department Coordinator)",
                "email": "chemistry@fergusson.edu",
                "office_location": "Chemistry Department Complex, 1st Floor",
                "bio": "Manages Organic & Analytical Chemistry practical schedules, chemical laboratory safety guidelines, and M.Sc. research project submissions."
            },
            {
                "username": "biotech_manager",
                "space_name": "Biotechnology & Life Sciences",
                "full_name": "Dr. Kavita Khobragade (Biotechnology Section)",
                "email": "biotech@fergusson.edu",
                "office_location": "Department of Biotechnology Building, Room 202",
                "bio": "Oversees Biotechnology & Life Sciences notices, molecular biology lab schedules, bio-entrepreneurship programs, and botanical garden excursions."
            },
            {
                "username": "arts_manager",
                "space_name": "Arts & Social Sciences (Kimaya)",
                "full_name": "Prof. Aniket Joshi (Arts & Social Sciences Coordinator)",
                "email": "arts.kimaya@fergusson.edu",
                "office_location": "Historic Arts Building, Room 15 (near Kimaya)",
                "bio": "Department coordinator for Economics, English, Psychology, and Political Science. Handles seminar registrations, book launches, and Kimaya theatre readings."
            },
            {
                "username": "hostel_manager",
                "space_name": "DES Hostels & FC Road Accommodation",
                "full_name": "Prof. Anand Patil (Chief Rector, DES Hostels)",
                "email": "hostels@fergusson.edu",
                "office_location": "DES Boys Hostel Office, FC Road Campus",
                "bio": "Responsible for Fergusson College Boys & Girls Hostels, room allotment, mess committee meetings, and verified student accommodation listings across Deccan & FC Road."
            },
            {
                "username": "placement_manager",
                "space_name": "Career Guidance & Placement Cell",
                "full_name": "Dr. Aparna Deshpande (Training & Placement Officer)",
                "email": "placements@fergusson.edu",
                "office_location": "Placement & Career Guidance Cell, Ground Floor Main Building",
                "bio": "Central placement portal for IT companies (TCS, Infosys, Cognizant, ZS Associates), data analyst jobs, research internships, and campus interviews."
            },
            {
                "username": "sports_manager",
                "space_name": "Fergusson Gymkhana & Sports",
                "full_name": "Prof. Suhasini Patil (Director, Fergusson Gymkhana)",
                "email": "gymkhana@fergusson.edu",
                "office_location": "Fergusson College Gymkhana Pavilion",
                "bio": "Coordinates inter-collegiate sports, University selections, Fergusson ground cricket tournaments, basketball team practices, and annual sports week."
            },
            {
                "username": "events_manager",
                "space_name": "Cultural Festivals & Clubs (MuktaChhand / Astitva)",
                "full_name": "Student Council Cultural Committee (MuktaChhand / Astitva)",
                "email": "cultural@fergusson.edu",
                "office_location": "Students Activity Centre (SAC), near Amphitheatre",
                "bio": "Organizes Fergusson's iconic cultural fests 'MuktaChhand' & 'Astitva', dramatic club productions at Kimaya, debating society, and music circle."
            },
            {
                "username": "library_manager",
                "space_name": "Bai Jerbai Wadia Library & Resources",
                "full_name": "Bai Jerbai Wadia Library Resource Desk",
                "email": "wadia.library@fergusson.edu",
                "office_location": "Bai Jerbai Wadia Library, Reference Section",
                "bio": "Bai Jerbai Wadia Library helpdesk. Book bank distribution, INFLIBNET access, research thesis archives, and extended study hall hours during exams."
            },
            {
                "username": "security_desk",
                "space_name": "Campus Lost & Found (FC Road Gate 1)",
                "full_name": "Campus Security & Lost Belongings Desk",
                "email": "security.lostfound@fergusson.edu",
                "office_location": "Main Entrance Gate No. 1, FC Road",
                "bio": "Dedicated desk at FC Road Main Gate to claim found items or register misplaced student IDs, wallets, laptops, and academic journals."
            }
        ]

        created_managers = {}
        for m in managers_data:
            target_space_id = created_spaces.get(m["space_name"])
            mgr = User(
                username=m["username"],
                password_hash=get_password_hash("manager123"),
                role=UserRole.SPACE_MANAGER,
                space_id=target_space_id,
                is_active=True,
                full_name=m["full_name"],
                email=m["email"],
                office_location=m["office_location"],
                bio=m["bio"]
            )
            db.add(mgr)
            db.flush()
            created_managers[m["username"]] = mgr

        now = datetime.now(timezone.utc).replace(tzinfo=None)
        in_7_days = now + timedelta(days=7)
        in_14_days = now + timedelta(days=14)
        in_21_days = now + timedelta(days=21)
        expired_3_days_ago = now - timedelta(days=3)

        # 4. Create Realistic Fergusson College Notices
        notices_data = [
            {
                "space_id": created_spaces["Autonomous College Notices"],
                "author_id": admin_user.id,
                "title": "Semester End Autonomous Examination (SEE) Timetable & Hall Ticket Notice",
                "description": "The Semester End Examination (SEE) for all Autonomous Under-Graduate (Arts & Science) and Post-Graduate degree courses will commence from November 18. Hall tickets can be collected from the Autonomous Exam Section, Main Building counter upon showing valid ID cards.",
                "category": NoticeCategory.EXAM,
                "is_important": True,
                "expires_at": in_14_days,
                "is_hidden": False,
                "attachment_url": "/static/uploads/sample_timetable.pdf"
            },
            {
                "space_id": created_spaces["Computer Science & IT Department"],
                "author_id": created_managers["cse_manager"].id,
                "title": "M.Sc. Computer Science & Data Science Practical Viva & Project Defense",
                "description": "Internal practical examination and Machine Learning project evaluation for M.Sc. CS Semester III will be conducted in Computer Lab 3 (Gauri Shankar Block). Students must carry their certified spiral-bound project reports and clean GitHub repositories.",
                "category": NoticeCategory.ACADEMIC,
                "is_important": True,
                "expires_at": in_7_days,
                "is_hidden": False,
                "attachment_url": None
            },
            {
                "space_id": created_spaces["Computer Science & IT Department"],
                "author_id": created_managers["cse_manager"].id,
                "title": "Annual Tech-Fest 'OASIS 2026' Coding Hackathon Registration",
                "description": "Department of Computer Science invites entries for OASIS 2026: 24-hour web dev hackathon, algorithmic bug-hunt, and tech debate. Attractive cash prizes and certificates for winners. Register at the CS Department office.",
                "category": NoticeCategory.EVENT,
                "is_important": True,
                "expires_at": in_14_days,
                "is_hidden": False,
                "attachment_url": None
            },
            {
                "space_id": created_spaces["Career Guidance & Placement Cell"],
                "author_id": created_managers["placement_manager"].id,
                "title": "Campus Placement Drive: Pune IT Hub Summer Internships 2026-27",
                "description": "Top IT & Product engineering firms from Hinjawadi Phase 1 & Magarpatta Cybercity are visiting campus for 6-month software engineering and data analytics internships. Eligibility: B.Sc. CS/Stats, M.Sc. CS with 60% aggregate. Register before Friday 5 PM.",
                "category": NoticeCategory.OPPORTUNITY,
                "is_important": True,
                "expires_at": in_14_days,
                "is_hidden": False,
                "attachment_url": None
            },
            {
                "space_id": created_spaces["Cultural Festivals & Clubs (MuktaChhand / Astitva)"],
                "author_id": created_managers["events_manager"].id,
                "title": "MuktaChhand 2026 Annual Cultural Fest: One-Act Play & Street Play Auditions",
                "description": "Fergusson College's premier Marathi & English drama circle is hosting auditions for the Purushottam Karandak and MuktaChhand festival at the Kimaya Open-Air Theatre on Saturday from 10:00 AM onwards. All enrolled students are welcome.",
                "category": NoticeCategory.EVENT,
                "is_important": True,
                "expires_at": in_7_days,
                "is_hidden": False,
                "attachment_url": None
            },
            {
                "space_id": created_spaces["Bai Jerbai Wadia Library & Resources"],
                "author_id": created_managers["library_manager"].id,
                "title": "Bai Jerbai Wadia Library: Book Bank Scheme & Extended Night Reading Hall Hours",
                "description": "Bai Jerbai Wadia Library will keep the Main Reading Hall open until 11:00 PM throughout the examination preparation month. Eligible scholarship students can collect semester reference textbooks under the Book Bank scheme from Counter 2.",
                "category": NoticeCategory.STUDY_MATERIAL,
                "is_important": False,
                "expires_at": in_21_days,
                "is_hidden": False,
                "attachment_url": None
            },
            {
                "space_id": created_spaces["DES Hostels & FC Road Accommodation"],
                "author_id": created_managers["hostel_manager"].id,
                "title": "DES Hostels: Room Allotment List for Odd Semester & Mess Fee Schedule",
                "description": "Selected candidate list for Boys Hostel (Block 1 & 2) and Girls Hostel has been displayed on the Hostel Office notice board on FC Road. Allotted residents must confirm admission and deposit mess fees by October 25.",
                "category": NoticeCategory.ACCOMMODATION,
                "is_important": False,
                "expires_at": in_7_days,
                "is_hidden": False,
                "attachment_url": None
            },
            {
                "space_id": created_spaces["DES Hostels & FC Road Accommodation"],
                "author_id": created_managers["hostel_manager"].id,
                "title": "Verified 2BHK Student Flat Available on BMCC Road (Walking Distance to FC)",
                "description": "Looking for 2 vegetarian flatmates for a semi-furnished 2BHK flat near Deccan Gymkhana / BMCC Road. Walking distance to Fergusson College gate, 24/7 water supply, inverter, and high-speed Wi-Fi.",
                "category": NoticeCategory.ACCOMMODATION,
                "is_important": False,
                "expires_at": in_14_days,
                "is_hidden": False,
                "attachment_url": None
            },
            {
                "space_id": created_spaces["Fergusson Gymkhana & Sports"],
                "author_id": created_managers["sports_manager"].id,
                "title": "Inter-Collegiate Cricket & Athletics Selection Trials on Fergusson Ground",
                "description": "Selection trials for the Fergusson College Cricket Team (SPPU Inter-Collegiate Trophy) and 100m/400m track events will take place on the college main ground at 6:30 AM tomorrow. Please bring your kit and sports shoes.",
                "category": NoticeCategory.EVENT,
                "is_important": False,
                "expires_at": in_7_days,
                "is_hidden": False,
                "attachment_url": None
            },
            {
                "space_id": created_spaces["Physics & Electronics Department"],
                "author_id": created_managers["physics_manager"].id,
                "title": "C.V. Raman Physics Complex: Optics & Laser Lab Schedule",
                "description": "All S.Y. and T.Y. B.Sc. Physics practical batches are notified to report to the Optics Laboratory in C.V. Raman building with signed lab journals. Safety goggles required for semiconductor laser experiments.",
                "category": NoticeCategory.ACADEMIC,
                "is_important": False,
                "expires_at": in_14_days,
                "is_hidden": False,
                "attachment_url": None
            },
            {
                "space_id": created_spaces["Campus Lost & Found (FC Road Gate 1)"],
                "author_id": created_managers["security_desk"].id,
                "title": "Lost Black Laptop Bag with Physics Journals near C.V. Raman Building",
                "description": "A black laptop bag containing Fergusson Physics practical journals, calculator, and an ID card was found near the botanical garden walkway. The rightful owner can claim it from Main Gate No. 1 Security Booth after verification.",
                "category": NoticeCategory.LOST_AND_FOUND,
                "is_important": False,
                "expires_at": in_7_days,
                "is_hidden": False,
                "attachment_url": None
            },
            {
                "space_id": created_spaces["Computer Science & IT Department"],
                "author_id": created_managers["cse_manager"].id,
                "title": "Previous Year Autonomous Question Papers Archive (2021-2025)",
                "description": "Consolidated ZIP repository containing autonomous end-semester examination papers for Data Structures, Python, DBMS, Operating Systems, and Advanced Java.",
                "category": NoticeCategory.STUDY_MATERIAL,
                "is_important": False,
                "expires_at": in_21_days,
                "is_hidden": False,
                "attachment_url": None
            },
            {
                "space_id": created_spaces["Computer Science & IT Department"],
                "author_id": created_managers["cse_manager"].id,
                "title": "Past Assignment 1 Submission Notice (Archived)",
                "description": "Demonstration archived notice from previous academic term to test expired notice filtering.",
                "category": NoticeCategory.ASSIGNMENT,
                "is_important": False,
                "expires_at": expired_3_days_ago,
                "is_hidden": False,
                "attachment_url": None
            }
        ]

        for n in notices_data:
            n["title"] = "[DEMO] " + n["title"]
            notice = Notice(**n)
            db.add(notice)

        db.commit()
        print("Successfully seeded Fergusson College (Autonomous), Pune data!")

    except Exception as e:
        db.rollback()
        print(f"Error seeding database: {e}")
        raise
    finally:
        db.close()

if __name__ == "__main__":
    seed_database()
