#!/usr/bin/env python3
"""
StudentHub V1 - Comprehensive Architecture & Code Explainer PDF Generator
Uses ReportLab to build a professional multi-page document with diagrams,
data flows, schema tables, and code deep dives.
"""

import os
import sys
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable
)
from reportlab.pdfgen import canvas

class NumberedCanvas(canvas.Canvas):
    """Two-pass canvas to dynamically compute and print total page count."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, page_count):
        self.saveState()
        self.setFont("Helvetica", 8)
        self.setFillColor(colors.HexColor("#64748b"))
        
        # Running Header (on pages after the first)
        if self._pageNumber > 1:
            self.drawString(54, letter[1] - 36, "StudentHub V1 — System Architecture, Data Flow & Codebase Technical Explainer")
            self.setStrokeColor(colors.HexColor("#e2e8f0"))
            self.setLineWidth(0.5)
            self.line(54, letter[1] - 42, letter[0] - 54, letter[1] - 42)

        # Running Footer (on all pages)
        self.setStrokeColor(colors.HexColor("#e2e8f0"))
        self.setLineWidth(0.5)
        self.line(54, 45, letter[0] - 54, 45)
        
        footer_text = f"StudentHub V1 Documentation  |  Confidential & Educational  |  Page {self._pageNumber} of {page_count}"
        self.drawRightString(letter[0] - 54, 32, footer_text)
        self.drawString(54, 32, "FastAPI • SQLAlchemy • React • Vite • SQLite")
        self.restoreState()


def build_explainer_pdf(output_path):
    doc = SimpleDocTemplate(
        output_path,
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=54,
        bottomMargin=54
    )

    styles = getSampleStyleSheet()
    
    # Custom Color Palette
    PRIMARY = colors.HexColor("#0f172a")     # Slate 900
    ACCENT = colors.HexColor("#4f46e5")      # Indigo 600
    MUTED = colors.HexColor("#64748b")       # Slate 500
    BG_LIGHT = colors.HexColor("#f8fafc")    # Slate 50
    BORDER = colors.HexColor("#e2e8f0")      # Slate 200
    EMERALD = colors.HexColor("#16a34a")     # Green 600
    AMBER = colors.HexColor("#d97706")       # Amber 600

    # Custom Typography Styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=24,
        leading=28,
        textColor=PRIMARY,
        spaceAfter=6
    )

    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=11,
        leading=16,
        textColor=MUTED,
        spaceAfter=18
    )

    h1_style = ParagraphStyle(
        'SectionHeading1',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=14,
        leading=18,
        textColor=PRIMARY,
        spaceBefore=14,
        spaceAfter=8,
        keepWithNext=True
    )

    h2_style = ParagraphStyle(
        'SectionHeading2',
        parent=styles['Heading3'],
        fontName='Helvetica-Bold',
        fontSize=11,
        leading=15,
        textColor=ACCENT,
        spaceBefore=10,
        spaceAfter=4,
        keepWithNext=True
    )

    body_style = ParagraphStyle(
        'BodyTextCustom',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9.5,
        leading=14,
        textColor=colors.HexColor("#1e293b"),
        spaceAfter=6
    )

    code_style = ParagraphStyle(
        'CodeSnippet',
        parent=styles['Code'],
        fontName='Courier',
        fontSize=8,
        leading=11,
        textColor=colors.HexColor("#0f172a")
    )

    badge_style = ParagraphStyle(
        'BadgeText',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=8,
        leading=10,
        textColor=colors.HexColor("#ffffff"),
        alignment=1
    )

    story = []

    # -------------------------------------------------------------
    # 1. HEADER TITLE BANNER
    # -------------------------------------------------------------
    story.append(Paragraph("StudentHub V1", title_style))
    story.append(Paragraph("System Architecture, End-to-End Data Flow & Codebase Technical Explainer", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=1.5, color=ACCENT, spaceAfter=14))

    # Meta Info Grid
    meta_data = [
        [
            Paragraph("<b>Version:</b> 1.0 (Demo Release)", body_style),
            Paragraph("<b>Backend:</b> Python 3.8+ / FastAPI / SQLAlchemy", body_style)
        ],
        [
            Paragraph("<b>Database:</b> SQLite (Zero Config)", body_style),
            Paragraph("<b>Frontend:</b> React 18 / Vite / Lucide Icons", body_style)
        ],
        [
            Paragraph("<b>Runtime Ports:</b> 8000 (Backend/SPA), 3000 (Dev)", body_style),
            Paragraph("<b>Auth:</b> JWT Bearer Tokens / Bcrypt Password Hashing", body_style)
        ]
    ]
    meta_table = Table(meta_data, colWidths=[250, 254])
    meta_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), BG_LIGHT),
        ('BOX', (0, 0), (-1, -1), 1, BORDER),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, BORDER),
        ('PADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(meta_table)
    story.append(Spacer(1, 14))

    # -------------------------------------------------------------
    # 2. EXECUTIVE SUMMARY & PROBLEM STATEMENT
    # -------------------------------------------------------------
    story.append(Paragraph("1. Executive Summary & Core Purpose", h1_style))
    summary_text = (
        "<b>StudentHub</b> is a centralized digital notice-board platform tailored for universities and colleges. "
        "Historically, campus communication is heavily fragmented across ephemeral WhatsApp group chats, informal Telegram channels, "
        "departmental emails, Instagram flyers, and physical cork boards. This leads to missed deadlines, lost academic resources, "
        "and confusion. StudentHub organizes college communications into structured digital <b>'Spaces'</b> (e.g., Computer Science, "
        "Mechanical, Exam Cell, Lost & Found, Opportunities) with distinct user roles, priority highlighting, and administrative veto power."
    )
    story.append(Paragraph(summary_text, body_style))

    # User Roles Breakdown Table
    story.append(Paragraph("User Roles & Authorization Matrix", h2_style))
    roles_data = [
        ["Role", "Authentication", "Permissions & Responsibilities"],
        ["Public Student", "None (Zero friction)", "Read all active Spaces, search keyword notices, download PDF/image attachments, view Important pinned notices, submit space creation requests."],
        ["Space Manager", "JWT Login (Username/Password)", "Scattered across specific assigned Space: Publish notices, upload attachments, edit owned notices, mark notices as Important, auto-expire notices."],
        ["Super Admin", "JWT Login (Central Root)", "Full administrative veto power: Create/disable spaces, provision manager accounts with auto-generated passwords, hide/delete any notice platform-wide."]
    ]
    roles_table = Table(roles_data, colWidths=[90, 110, 304])
    roles_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), PRIMARY),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 8.5),
        ('BACKGROUND', (0, 1), (-1, -1), colors.white),
        ('BOX', (0, 0), (-1, -1), 1, BORDER),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, BORDER),
        ('PADDING', (0, 0), (-1, -1), 6),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ]))
    story.append(roles_table)
    story.append(Spacer(1, 14))

    # -------------------------------------------------------------
    # 3. HIGH LEVEL SYSTEM ARCHITECTURE & TOPOLOGY
    # -------------------------------------------------------------
    story.append(Paragraph("2. System Architecture & Topology", h1_style))
    arch_desc = (
        "StudentHub employs a decoupled client-server architecture with an integrated unified distribution mode. "
        "The backend is a high-performance <b>FastAPI</b> application communicating via standard RESTful JSON endpoints. "
        "The frontend is a modern <b>React 18 Single-Page Application (SPA)</b> bundled via Vite. "
        "In production or portable mode, FastAPI mounts the pre-compiled React distribution directly, eliminating the need for Node.js."
    )
    story.append(Paragraph(arch_desc, body_style))

    # Architecture Box Diagram
    arch_diagram_data = [
        [Paragraph("<b>[ CLIENT TIER ]</b><br/>Web Browser (Desktop / Mobile / Tablet)<br/>React 18 SPA + React Router v6 + Axios Client + Lucide Icons", body_style)],
        [Paragraph("⬇  <i>HTTP Requests (/api/*, /static/*, /assets/*) — Port 8000</i>", body_style)],
        [Paragraph("<b>[ WEB & ROUTING TIER ]</b><br/>FastAPI Gateway + Uvicorn ASGI Server<br/>CORS Middleware • StaticFiles Mount (/static/uploads) • SPA Fallback Handler", body_style)],
        [Paragraph("⬇  <i>Dependency Injection & Authentication Interceptors</i>", body_style)],
        [Paragraph("<b>[ APPLICATION CONTROLLERS (Routers) ]</b><br/>• <b>public_router:</b> Spaces, Notice Board, Filtered Search<br/>• <b>manager_router:</b> Scoped Notice CRUD, Analytics Stats<br/>• <b>admin_router:</b> Space Lifecycle, Manager Provisioning, Veto Control<br/>• <b>auth_router:</b> Login, Token Issue & Verification<br/>• <b>upload_router:</b> Multi-part Document & Image Ingestion", body_style)],
        [Paragraph("⬇  <i>SQLAlchemy 2.0 ORM Session Interface</i>", body_style)],
        [Paragraph("<b>[ PERSISTENCE TIER ]</b><br/>SQLite Database (studenthub.db) • WAL Journaling Mode<br/>Tables: users, spaces, notices, space_requests", body_style)]
    ]
    arch_table = Table(arch_diagram_data, colWidths=[504])
    arch_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, 0), colors.HexColor("#e0e7ff")),
        ('BACKGROUND', (0, 1), (0, 1), colors.HexColor("#f8fafc")),
        ('BACKGROUND', (0, 2), (0, 2), colors.HexColor("#e0f2fe")),
        ('BACKGROUND', (0, 3), (0, 3), colors.HexColor("#f8fafc")),
        ('BACKGROUND', (0, 4), (0, 4), colors.HexColor("#f3e8ff")),
        ('BACKGROUND', (0, 5), (0, 5), colors.HexColor("#f8fafc")),
        ('BACKGROUND', (0, 6), (0, 6), colors.HexColor("#fef3c7")),
        ('BOX', (0, 0), (-1, -1), 1, BORDER),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, BORDER),
        ('PADDING', (0, 0), (-1, -1), 5),
        ('ALIGN', (0, 1), (0, 1), 'CENTER'),
        ('ALIGN', (0, 3), (0, 3), 'CENTER'),
        ('ALIGN', (0, 5), (0, 5), 'CENTER'),
    ]))
    story.append(arch_table)
    story.append(Spacer(1, 14))

    # Page Break for Clean Layout
    story.append(PageBreak())

    # -------------------------------------------------------------
    # 4. DATA MODELS & DATABASE SCHEMA
    # -------------------------------------------------------------
    story.append(Paragraph("3. Database Schema & Entity Relationships", h1_style))
    story.append(Paragraph(
        "The persistence layer is modeled with SQLAlchemy 2.0 ORM using declarative bases. "
        "Four relational tables form the backbone of the platform:", body_style
    ))

    # Table 1: Users
    story.append(Paragraph("Table: users", h2_style))
    users_schema = [
        ["Column", "Type", "Constraints", "Description"],
        ["id", "Integer", "PRIMARY KEY, AUTOINCREMENT", "Unique user identifier"],
        ["username", "String(50)", "UNIQUE, INDEX, NOT NULL", "Unique handle used for login"],
        ["hashed_password", "String(255)", "NOT NULL", "Bcrypt hashed credential"],
        ["role", "Enum(Role)", "NOT NULL", "SUPER_ADMIN or SPACE_MANAGER"],
        ["space_id", "Integer", "FOREIGN KEY (spaces.id), NULLABLE", "Assigned Space for managers"],
        ["is_active", "Boolean", "DEFAULT True", "Account activation flag"],
        ["created_at", "DateTime", "DEFAULT utcnow()", "Account provisioning timestamp"]
    ]
    t_users = Table(users_schema, colWidths=[85, 80, 140, 199])
    t_users.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), PRIMARY),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 8),
        ('BACKGROUND', (0, 1), (-1, -1), colors.white),
        ('BOX', (0, 0), (-1, -1), 1, BORDER),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, BORDER),
        ('PADDING', (0, 0), (-1, -1), 4.5),
    ]))
    story.append(t_users)
    story.append(Spacer(1, 10))

    # Table 2: Spaces
    story.append(Paragraph("Table: spaces", h2_style))
    spaces_schema = [
        ["Column", "Type", "Constraints", "Description"],
        ["id", "Integer", "PRIMARY KEY, AUTOINCREMENT", "Unique Space identifier"],
        ["name", "String(100)", "UNIQUE, INDEX, NOT NULL", "Display name (e.g., CSE Department)"],
        ["description", "Text", "NOT NULL", "Guidelines and purpose of this notice board"],
        ["college", "String(100)", "NOT NULL", "Parent educational institution"],
        ["type", "Enum(SpaceType)", "NOT NULL", "DEPARTMENT, COLLEGE, COMMUNITY, etc."],
        ["is_active", "Boolean", "DEFAULT True", "Public visibility toggle controlled by Admin"],
        ["created_at", "DateTime", "DEFAULT utcnow()", "Creation timestamp"]
    ]
    t_spaces = Table(spaces_schema, colWidths=[85, 80, 140, 199])
    t_spaces.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), PRIMARY),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 8),
        ('BACKGROUND', (0, 1), (-1, -1), colors.white),
        ('BOX', (0, 0), (-1, -1), 1, BORDER),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, BORDER),
        ('PADDING', (0, 0), (-1, -1), 4.5),
    ]))
    story.append(t_spaces)
    story.append(Spacer(1, 10))

    # Table 3: Notices
    story.append(Paragraph("Table: notices", h2_style))
    notices_schema = [
        ["Column", "Type", "Constraints", "Description"],
        ["id", "Integer", "PRIMARY KEY, AUTOINCREMENT", "Unique notice identifier"],
        ["title", "String(200)", "INDEX, NOT NULL", "Announcement headline"],
        ["description", "Text", "NOT NULL", "Full notice markdown / text body"],
        ["category", "Enum(Category)", "NOT NULL", "ACADEMIC, EXAM, EVENT, OPPORTUNITY, etc."],
        ["is_important", "Boolean", "DEFAULT False", "Pins notice to top with visual red badge"],
        ["is_expired", "Boolean", "DEFAULT False", "Automatically set when expires_at has passed"],
        ["is_hidden", "Boolean", "DEFAULT False", "Admin veto toggle to suppress from public feed"],
        ["expires_at", "DateTime", "NULLABLE", "Optional notice sunset date"],
        ["attachment_url", "String(500)", "NULLABLE", "URL to uploaded PDF or image"],
        ["space_id", "Integer", "FOREIGN KEY (spaces.id)", "Parent Space where notice lives"],
        ["created_by", "Integer", "FOREIGN KEY (users.id)", "Manager or Admin who authored notice"]
    ]
    t_notices = Table(notices_schema, colWidths=[85, 80, 140, 199])
    t_notices.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), PRIMARY),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 8),
        ('BACKGROUND', (0, 1), (-1, -1), colors.white),
        ('BOX', (0, 0), (-1, -1), 1, BORDER),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, BORDER),
        ('PADDING', (0, 0), (-1, -1), 4),
    ]))
    story.append(t_notices)
    story.append(Spacer(1, 14))

    # -------------------------------------------------------------
    # 5. REQUEST LIFECYCLE & DATA FLOW
    # -------------------------------------------------------------
    story.append(Paragraph("4. End-to-End Request & Data Flow", h1_style))
    story.append(Paragraph(
        "To illustrate how the system executes operations, here are the step-by-step lifecycles of the two primary system actions:", body_style
    ))

    # Flow 1: Notice Publishing
    story.append(Paragraph("Workflow A: Space Manager Notice Creation Flow", h2_style))
    flow_a_data = [
        ["Step", "Layer", "Execution Detail"],
        ["1", "Browser (React)", "Manager fills title, description, category, expiry date, and attaches an optional PDF in CreateNotice.jsx."],
        ["2", "Axios Client", "Attaches JWT Token from localStorage via request interceptor (Authorization: Bearer <token>). Dispatches POST /api/upload if file present, then POST /api/manager/notices."],
        ["3", "FastAPI Gateway", "CORS validation passes. Dependency injection runs: get_current_user extracts JWT, decodes payload using HS256 secret, and asserts user.role == SPACE_MANAGER."],
        ["4", "Manager Router", "Ensures manager is assigned to the target space_id. Compares expires_at with naive datetime.utcnow() to evaluate expiration status."],
        ["5", "SQLAlchemy ORM", "Instantiates Notice model, adds to active db.session, calls db.commit(), and db.refresh(notice)."],
        ["6", "Pydantic Schema", "Converts model to NoticeResponse schema with space_name and manager_name enriched. Returns HTTP 201 Created."],
        ["7", "React State Update", "React Router redirects manager to /manager/dashboard. Real-time notice feed and space counters refresh."]
    ]
    t_flow_a = Table(flow_a_data, colWidths=[30, 85, 389])
    t_flow_a.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), ACCENT),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 8),
        ('BACKGROUND', (0, 1), (-1, -1), colors.white),
        ('BOX', (0, 0), (-1, -1), 1, BORDER),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, BORDER),
        ('PADDING', (0, 0), (-1, -1), 4.5),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ]))
    story.append(t_flow_a)
    story.append(Spacer(1, 10))

    # Flow 2: Student Discovery & Search
    story.append(Paragraph("Workflow B: Public Student Notice Search Flow", h2_style))
    flow_b_data = [
        ["Step", "Layer", "Execution Detail"],
        ["1", "Browser (React)", "Student types query 'timetable' and selects 'Exam' category in SearchNotices.jsx."],
        ["2", "Axios Client", "Sends GET /api/notices/search?q=timetable&category=EXAM&include_expired=false without requiring any authentication headers."],
        ["3", "Public Router", "Constructs parameterized SQL query using SQLAlchemy ilike for case-insensitive title and description matching."],
        ["4", "Database Engine", "Executes WHERE is_hidden = False AND (is_expired = False) ORDER BY is_important DESC, created_at DESC."],
        ["5", "FastAPI Response", "Serializes array of matching notices as JSON. Browser displays cards with '🔴 IMPORTANT' badges elevated to the top."]
    ]
    t_flow_b = Table(flow_b_data, colWidths=[30, 85, 389])
    t_flow_b.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), PRIMARY),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 8),
        ('BACKGROUND', (0, 1), (-1, -1), colors.white),
        ('BOX', (0, 0), (-1, -1), 1, BORDER),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, BORDER),
        ('PADDING', (0, 0), (-1, -1), 4.5),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ]))
    story.append(t_flow_b)
    story.append(Spacer(1, 14))

    # Page Break for Clean Layout
    story.append(PageBreak())

    # -------------------------------------------------------------
    # 6. AUTHENTICATION & SECURITY ARCHITECTURE
    # -------------------------------------------------------------
    story.append(Paragraph("5. Authentication & Security Implementation", h1_style))
    story.append(Paragraph(
        "StudentHub implements stateless, token-based authentication using standard <b>JSON Web Tokens (JWT)</b> with <b>Bcrypt password hashing</b>.", body_style
    ))

    auth_breakdown = [
        ["Security Component", "Implementation & Mechanism"],
        ["Password Storage", "Passwords are never saved in plaintext. During user creation, Passlib hash(password) applies salted bcrypt rounds. On login, verify(password, hashed_password) evaluates equality."],
        ["Token Issuance", "POST /api/auth/login issues an encoded JWT signed with HMAC-SHA256 (HS256) containing sub (username), role, and an exp expiration set to 24 hours."],
        ["Client Injection", "React Axios client interceptor (client.js) automatically injects Authorization: Bearer <token> on every outgoing request if token exists in localStorage."],
        ["Route Guards", "FastAPI dependencies get_current_user, require_manager, and require_admin enforce role hierarchy. In React, protected routes redirect unauthorized users to login."]
    ]
    t_auth = Table(auth_breakdown, colWidths=[120, 384])
    t_auth.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), PRIMARY),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 8.5),
        ('BACKGROUND', (0, 1), (-1, -1), colors.white),
        ('BOX', (0, 0), (-1, -1), 1, BORDER),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, BORDER),
        ('PADDING', (0, 0), (-1, -1), 6),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ]))
    story.append(t_auth)
    story.append(Spacer(1, 14))

    # -------------------------------------------------------------
    # 7. CODEBASE DIRECTORY STRUCTURE & KEY FILES
    # -------------------------------------------------------------
    story.append(Paragraph("6. Codebase Structure & Key Responsibilities", h1_style))
    
    code_files_data = [
        ["Path", "Role & Key Responsibility"],
        ["run.py / run.bat", "Single-click executable launcher: verifies Python dependencies, auto-seeds DB, opens browser, and serves application."],
        ["backend/main.py", "FastAPI app instance, CORS middleware, API router registration, static upload mounting, and SPA fallback server."],
        ["backend/models.py", "Declarative SQLAlchemy ORM entities: User, Space, Notice, SpaceRequest, and Enums."],
        ["backend/schemas.py", "Pydantic validation schemas enforcing strict request payload and response JSON formats."],
        ["backend/auth.py", "Bcrypt hashing, JWT encoding/decoding, and FastAPI route security dependency functions."],
        ["backend/seed.py", "Idempotent database seeder creating initial college departments, demo accounts, and notices."],
        ["backend/routers/", "public_router.py (read-only board), manager_router.py (scoped CRUD), admin_router.py (veto & provisioning), upload_router.py (attachments)."],
        ["frontend/src/App.jsx", "React Router v6 routing table declaring all public, manager, and administrative view routes."],
        ["frontend/src/context/", "AuthContext.jsx manages active JWT token, user profile, and persistent session state."],
        ["frontend/src/index.css", "Modern academic design system with curated shades of white, subtle slate borders, and card elevations."]
    ]
    t_code = Table(code_files_data, colWidths=[130, 374])
    t_code.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), PRIMARY),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 8.5),
        ('BACKGROUND', (0, 1), (-1, -1), colors.white),
        ('BOX', (0, 0), (-1, -1), 1, BORDER),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, BORDER),
        ('PADDING', (0, 0), (-1, -1), 5),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ]))
    story.append(t_code)
    story.append(Spacer(1, 14))

    # -------------------------------------------------------------
    # 8. HOW TO RUN & VERIFY
    # -------------------------------------------------------------
    story.append(Paragraph("7. Instant Zero-Setup Execution Guide", h1_style))
    story.append(Paragraph(
        "StudentHub includes an embedded production distribution mode that eliminates all external setup friction:", body_style
    ))
    
    run_steps = [
        ["Platform", "Command / Action", "What Happens Under the Hood"],
        ["Windows", "Double click run.bat", "Checks Python 3.8+ on PATH. Launches run.py which installs any missing packages, starts FastAPI on port 8000, and opens http://localhost:8000 automatically."],
        ["macOS / Linux", "python3 run.py", "Executes the cross-platform runner. Seeds database if not present, binds uvicorn to 127.0.0.1:8000, and launches default browser."],
        ["Developer", "npm run dev (in frontend/)", "Runs Vite Hot Module Replacement (HMR) dev server on port 3000 with API reverse-proxy to port 8000 for live frontend code editing."]
    ]
    t_run = Table(run_steps, colWidths=[80, 140, 284])
    t_run.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), ACCENT),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 8.5),
        ('BACKGROUND', (0, 1), (-1, -1), colors.white),
        ('BOX', (0, 0), (-1, -1), 1, BORDER),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, BORDER),
        ('PADDING', (0, 0), (-1, -1), 6),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ]))
    story.append(t_run)
    story.append(Spacer(1, 14))

    # Build the document
    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"[+] Successfully generated explainer PDF at: {output_path}")

if __name__ == "__main__":
    out_dir = r"c:\Users\Atharva\OneDrive\Desktop"
    pdf_file = os.path.join(out_dir, "StudentHub_Architecture_and_Code_Explainer.pdf")
    build_explainer_pdf(pdf_file)
    # Also save a copy inside the project
    proj_copy = os.path.join(r"c:\Users\Atharva\OneDrive\Desktop\StudentHelp", "StudentHub_Architecture_and_Code_Explainer.pdf")
    import shutil
    shutil.copyfile(pdf_file, proj_copy)
    print(f"[+] Successfully copied PDF to project root: {proj_copy}")
