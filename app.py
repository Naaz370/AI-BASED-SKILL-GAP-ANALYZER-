from flask import Flask, render_template, request, jsonify, session, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_wtf.csrf import CSRFProtect
from database import db, User, SkillAnalysis
from ai_engine import matcher
from data import JOB_ROLES, COURSES, JOBS, get_courses_for_skill, SKILL_DESCRIPTIONS, validate_skills
from dotenv import load_dotenv
import os
from datetime import datetime
from functools import wraps
import re
import html

COMMON_WEAK_PASSWORDS = {
    'password', '123456', '12345678', 'qwerty', 'abc123', 'monkey', 'letmein',
    'trustno1', 'dragon', 'baseball', 'iloveyou', 'master', 'sunshine', 'ashley',
    'bailey', 'passw0rd', 'shadow', 'admin', 'qwerty123', 'password123',
    'admin123', 'welcome', '123123', '000000', '111111', 'password!', '123456789',
    'python', 'flask', 'django', 'test', 'demo', 'user', 'root', 'test123'
}

def validate_password_strength(password):
    """
    Check password strength and return score + warnings
    
    Returns:
        {
            'strength': 'weak' | 'medium' | 'strong',
            'score': 0-100,
            'warnings': ['...']
        }
    """
    warnings = []
    score = 0
    
    # ✅ FIX: Check length - MUST be >= 8 (was < 4, now < 8)
    if len(password) < 8:
        warnings.append("⚠️ Password too short (min 8 characters)")
    else:
        score += 15
    
    # Check for uppercase
    if not re.search(r'[A-Z]', password):
        warnings.append("⚠️ Add uppercase letters (A-Z)")
    else:
        score += 20
    
    # Check for lowercase
    if not re.search(r'[a-z]', password):
        warnings.append("⚠️ Add lowercase letters (a-z)")
    else:
        score += 20
    
    # Check for numbers
    if not re.search(r'\d', password):
        warnings.append("⚠️ Add numbers (0-9)")
    else:
        score += 20
    
    # Check for special characters
    if not re.search(r'[!@#$%^&*()_+=\-\[\]{};:\'",.<>?/\\|`~]', password):
        warnings.append("⚠️ Add special characters (!@#$%^&*)")
    else:
        score += 15
    
    # Check if common weak password
    if password.lower() in COMMON_WEAK_PASSWORDS:
        warnings.insert(0, "🚨 This password is too common (found in data breaches)")
        score = min(score, 20)  # Cap at 20 if weak password
    
    # Determine strength
    if score >= 80:
        strength = 'strong'
    elif score >= 50:
        strength = 'medium'
    else:
        strength = 'weak'
    
    return {
        'strength': strength,
        'score': min(100, score),
        'warnings': warnings
    }

def sanitize_input(user_input):
    """Sanitize user input to prevent XSS attacks"""
    if not user_input:
        return ""
    # Escape HTML special characters
    sanitized = html.escape(user_input, quote=True)
    # Remove any script tags
    sanitized = re.sub(r'<script[^>]*>.*?</script>', '', sanitized, flags=re.IGNORECASE)
    sanitized = re.sub(r'javascript:', '', sanitized, flags=re.IGNORECASE)
    return sanitized

app = Flask(__name__)

SECRET_KEY = os.environ.get('FLASK_SECRET_KEY', 'dev-key-change-in-production')
app.config['SECRET_KEY'] = SECRET_KEY

DATABASE_URL = os.environ.get('DATABASE_URL')
if DATABASE_URL:
    # Production (PostgreSQL on Render)
    app.config['SQLALCHEMY_DATABASE_URI'] = DATABASE_URL
else:
    # Local development (SQLite)
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'

# Other configurations
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['WTF_CSRF_ENABLED'] = True
app.config['WTF_CSRF_TIME_LIMIT'] = None  # Disable CSRF token time limit
app.config['SESSION_COOKIE_SECURE'] = True  # Only send cookie over HTTPS in production
app.config['SESSION_COOKIE_HTTPONLY'] = True  # Prevent JavaScript access to cookies
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'  # Prevent CSRF
app.config['PERMANENT_SESSION_LIFETIME'] = 86400  # 24 hours session timeout

db.init_app(app)

limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"]
)

csrf = CSRFProtect(app)
login_limiter = limiter.limit("5 per 3 minutes")

# Create database tables and demo user when app starts
with app.app_context():
    db.create_all()
    
    # Create demo account if it doesn't exist
    demo_user = User.query.filter_by(username='demo').first()
    if not demo_user:
        demo_user = User(
            username='demo',
            email='demo@skillanalyzer.app'
        )
        demo_user.set_password('Demo@123')  # Strong password instead of plain "demo"
        db.session.add(demo_user)
        db.session.commit()
        print("✅ Demo account created: username=demo, password=Demo@123")

# ========== HELPER FUNCTIONS ==========

def login_required(f):
    """Decorator to check if user is logged in"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash("Please login first", "warning")
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def _categorize_skills(skills_list, job_role):
    """
    Organize skills into beginner/intermediate/advanced groups.
    Safe fallback: returns None if categorization unavailable.
    """
    try:
        categorized = {
            'beginner': [],
            'intermediate': [],
            'advanced': []
        }
        
        role_data = JOB_ROLES.get(job_role, {})
        skills_categorized = role_data.get('skills_categorized', {})
        
        if not skills_categorized:
            return None  # No categorization available
        
        # Normalize input skills to lowercase
        input_skills_lower = {s.strip().lower(): s for s in skills_list}
        
        # Group skills into categories
        for level in ['beginner', 'intermediate', 'advanced']:
            for skill in skills_categorized.get(level, []):
                skill_lower = skill.lower()
                if skill_lower in input_skills_lower:
                    categorized[level].append(skill)
        
        # Only return categorized if we found at least some skills
        if any(categorized.values()):
            return categorized
    except Exception as e:
        print(f"[CATEGORIZE] Warning: {str(e)} - falling back to flat list")
    
    return None

# ========== AUTHENTICATION ROUTES ==========

@app.route('/register', methods=['GET', 'POST'])
@limiter.limit("5 per minute")
def register():
    """
    Register new user
    GET: Show registration form
    POST: Create new user account
    """
    if request.method == 'POST':
        # Get form data and sanitize
        username = sanitize_input(request.form.get('username', '').strip())
        email = sanitize_input(request.form.get('email', '').strip())
        password = request.form.get('password', '').strip()
        confirm = request.form.get('confirm_password', '').strip()
        
        # Validation
        if not all([username, email, password, confirm]):
            flash("❌ All fields are required", "error")
            return redirect(url_for('register'))
        
        # Length validation
        if len(username) < 3:
            flash("❌ Username must be at least 3 characters", "error")
            return redirect(url_for('register'))
        
        if len(username) > 50:
            flash("❌ Username is too long (max 50 characters)", "error")
            return redirect(url_for('register'))
        
        # Password validation
        if password != confirm:
            flash("❌ Passwords do not match", "error")
            return redirect(url_for('register'))
        
        # Check password strength (FIXED: now properly checks 8+ chars)
        ps = validate_password_strength(password)
        if ps['strength'] != 'strong':
            flash(f"❌ Password is too weak. {' '.join(ps['warnings'][:2])}", "error")
            return redirect(url_for('register'))
        
        # Check if username already exists
        if User.query.filter_by(username=username).first():
            flash("❌ Username already taken. Please choose another.", "error")
            return redirect(url_for('register'))
        
        # Check if email already exists
        if User.query.filter_by(email=email).first():
            flash("❌ Email already registered. Please login or use another email.", "error")
            return redirect(url_for('register'))
        
        # Create new user
        try:
            new_user = User(username=username, email=email)
            new_user.set_password(password)  # Encrypt password
            db.session.add(new_user)
            db.session.commit()
            flash("✅ Account created successfully! Please login.", "success")
            return redirect(url_for('login'))
        except Exception as e:
            db.session.rollback()
            flash(f"❌ Registration error. Please try again.", "error")
            return redirect(url_for('register'))
    
    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
@login_limiter
def login():
    """
    User login
    GET: Show login form
    POST: Authenticate user
    """
    if request.method == 'POST':
        username = sanitize_input(request.form.get('username', '').strip())
        password = request.form.get('password', '').strip()
        
        if not username or not password:
            flash("❌ Username and password required", "error")
            return redirect(url_for('login'))
        
        # Find user
        user = User.query.filter_by(username=username).first()
        
        # Check if user exists and password is correct
        if user and user.check_password(password):
            session['user_id'] = user.id
            session['username'] = user.username
            flash(f"✅ Welcome back, {username}!", "success")
            
            # Redirect to 'next' page if it exists (like results), otherwise index
            next_page = request.args.get('next')
            return redirect(next_page or url_for('index'))
        
        # Invalid credentials
        flash("❌ Invalid username or password", "error")
        return redirect(url_for('login', next=request.args.get('next')))
    
    return render_template('login.html')


@app.route('/login-locked')
def login_locked():
    """Display account locked page after too many login attempts"""
    return render_template('login-locked.html')


@app.route('/logout')
def logout():
    """Clear session and logout user"""
    if 'username' in session:
        flash(f"✅ Goodbye {session['username']}! You've been logged out.", "info")
    session.clear()
    return redirect(url_for('index'))


# ========== MAIN ROUTES ==========

@app.route('/')
def index():
    """
    Main landing page with the Skill Analyzer form
    - Visible to both guests and logged-in users
    """
    return render_template(
        'landing.html', 
        job_roles=list(JOB_ROLES.keys())
    )


@app.route('/dashboard')
@login_required
def dashboard():
    """Show user's analysis history and insights"""
    try:
        analyses = SkillAnalysis.query.filter_by(
            user_id=session['user_id']
        ).order_by(SkillAnalysis.created_at.desc()).all()
        
        return render_template(
            'dashboard.html', 
            analyses=analyses, 
            job_roles=JOB_ROLES
        )
    except Exception as e:
        print(f"[DASHBOARD] ERROR: {str(e)}")
        flash("Error loading dashboard.", "error")
        return redirect(url_for('index'))


@app.route('/analyzer')
@login_required
def analyzer():
    """Show the skill analyzer page"""
    try:
        return render_template('analyzer.html', job_roles=JOB_ROLES)
    except Exception as e:
        print(f"[ANALYZER] ERROR: {str(e)}")
        flash("Error loading analyzer.", "error")
        return redirect(url_for('index'))


@app.route('/analyze', methods=['POST'])
@limiter.limit("10 per minute")
def analyze():
    """
    Main AI analysis endpoint
    Uses SkillMatcher (TF-IDF + Cosine Similarity) from ai_engine.py
    """
    
    try:
        # Get form data
        user_skills = request.form.get('user_skills', '').strip()
        job_role = request.form.get('job_role', '').strip()
        
        # Input validation
        if not user_skills:
            flash('Please enter your skills', 'error')
            return redirect(url_for('index'))
            
        if not job_role or job_role not in JOB_ROLES:
            flash('Please select a valid job role', 'error')
            return redirect(url_for('index'))
        
        # ===== VALIDATE & CLEAN USER SKILLS =====
        validation = validate_skills(user_skills)
        
        # If no valid skills at all, reject
        if not validation['valid_skills']:
            flash('None of the skills you entered are recognized. Please check spelling and try again.', 'error')
            return redirect(url_for('index'))
        
        # Warn about invalid skills that were ignored
        if validation['invalid_skills']:
            ignored = ', '.join(validation['invalid_skills'])
            flash(f'⚠️ Ignored unrecognized skills: {ignored}', 'warning')
        
        # Notify about auto-corrected typos
        if validation['corrections']:
            fixes = ', '.join([f'"{orig}" → {fixed}' for orig, fixed in validation['corrections'].items()])
            flash(f'✏️ Auto-corrected: {fixes}', 'info')
        
        # Use ONLY the cleaned, validated skills for AI matching
        cleaned_skills = validation['cleaned_input']
        
        # ===== USE AI ENGINE (SkillMatcher) FOR ANALYSIS =====
        match_percentage, missing_skills = matcher.get_match_score(cleaned_skills, job_role)
        
        # Get matched skills (required skills minus missing ones)
        required_skills = JOB_ROLES[job_role]['skills']
        missing_lower = [s.lower() for s in missing_skills]
        matched_skills = [s for s in required_skills if s.lower() not in missing_lower]
        total_skills = len(required_skills)
        
        # Get course recommendations for missing skills
        courses = []
        for skill in missing_skills:
            course = get_courses_for_skill(skill)
            if course:
                courses.append({
                    "skill": skill,
                    "yt_master": course.get("yt_master", ""),
                    "free_alt": course.get("free_alt", ""),
                    "paid": course.get("paid", "")
                })
        
        # Save to DB safely if user is logged in
        try:
            if 'user_id' in session:
                analysis = SkillAnalysis(
                    user_id=session['user_id'],
                    job_role=job_role,
                    user_skills=cleaned_skills,
                    match_percentage=match_percentage,
                    missing_skills=','.join(missing_skills)
                )
                db.session.add(analysis)
                db.session.commit()
        except Exception as db_err:
            print("DB Error:", str(db_err))
            db.session.rollback()
        
        # Add categorized skills for display
        matched_categorized = _categorize_skills(matched_skills, job_role)
        missing_categorized = _categorize_skills(missing_skills, job_role)
        
        # Render results
        return render_template(
            'results.html',
            job_role=job_role,
            match_percentage=match_percentage,
            matched_skills=matched_skills,
            missing_skills=missing_skills,
            matched_skills_categorized=matched_categorized,
            missing_skills_categorized=missing_categorized,
            courses=courses,
            salary_range=JOB_ROLES[job_role].get('salary', 'Not available'),
            demand_level=JOB_ROLES[job_role].get('demand', 'High'),
            total_skills=total_skills,
            skill_descriptions=SKILL_DESCRIPTIONS
        )
        
    except Exception as e:
        print("CRITICAL ERROR:", str(e))
        import traceback
        traceback.print_exc()
        flash('An error occurred. Please try again.', 'error')
        return redirect(url_for('index'))




@app.route('/api/history')
@login_required
def get_history():
    """API endpoint to get user's history as JSON"""
    try:
        analyses = SkillAnalysis.query.filter_by(
            user_id=session['user_id']
        ).order_by(SkillAnalysis.created_at.desc()).all()
        
        history_data = [a.to_dict() for a in analyses]
        
        return jsonify({
            "success": True, 
            "history": history_data
        }), 200
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


@app.route('/profile')
@login_required
def profile():
    """Show user profile"""
    try:
        print(f"[PROFILE] Loading profile for user_id: {session.get('user_id')}")
        user = User.query.get(session['user_id'])
        if not user:
            print(f"[PROFILE] User not found")
            flash("User not found", "error")
            return redirect(url_for('login'))
        
        print(f"[PROFILE] User found: {user.username}")
        analyses_count = SkillAnalysis.query.filter_by(user_id=user.id).count()
        print(f"[PROFILE] Render OK - {analyses_count} analyses")
        return render_template('profile.html', user=user, analyses_count=analyses_count)
    except Exception as e:
        import traceback
        print(f"[PROFILE] ERROR: {type(e).__name__}: {str(e)}")
        traceback.print_exc()
        flash("Error loading profile. Please try again.", "error")
        return redirect(url_for('index'))


@app.route('/view-analysis/<int:analysis_id>')
@login_required
def view_analysis(analysis_id):
    """View a saved analysis from dashboard"""
    try:
        analysis = SkillAnalysis.query.get_or_404(analysis_id)
        
        # Check if this analysis belongs to the logged-in user
        if analysis.user_id != session.get('user_id'):
            flash("You don't have permission to view this analysis", "error")
            return redirect(url_for('dashboard'))
        
        job_role = analysis.job_role
        user_skills = analysis.user_skills
        match_percentage = analysis.match_percentage
        missing_skills = [s.strip() for s in analysis.missing_skills.split(',') if s.strip()]
        
        # Get course recommendations for missing skills
        courses = matcher.get_recommended_courses(missing_skills, job_role)
        
        # Flatten courses
        flat_courses = []
        for skill_name, skill_courses in courses.items():
            if isinstance(skill_courses, list):
                for course in skill_courses:
                    flat_courses.append(course)
            else:
                flat_courses.append(skill_courses)
        
        # Get matched skills
        # Skills are now stored as a list, not a comma-separated string
        all_skills = JOB_ROLES[job_role].get('skills', [])
        user_skill_list = [s.strip().lower() for s in user_skills.split(',')]
        matched_skills = [s for s in all_skills if s.lower() in user_skill_list]
        
        # Add categorized skills for display
        matched_categorized = _categorize_skills(matched_skills, job_role)
        missing_categorized = _categorize_skills(missing_skills, job_role)
        
        return render_template('results.html',
            match_percentage=match_percentage,
            matched_skills=matched_skills,
            missing_skills=missing_skills,
            matched_skills_categorized=matched_categorized,
            missing_skills_categorized=missing_categorized,
            job_role=job_role,
            user_skills=user_skills,
            job_description=JOB_ROLES[job_role].get('description', 'N/A'),
            salary_range=JOB_ROLES[job_role].get('salary', 'N/A'),
            job_growth=JOB_ROLES[job_role].get('growth', '+15%'),
            demand_level=JOB_ROLES[job_role].get('demand', 'High'),
            demand_description='Strong market demand',
            top_companies=JOB_ROLES[job_role].get('top_companies', []),
            learning_path=missing_skills,
            recommended_courses=flat_courses,
            skill_descriptions=SKILL_DESCRIPTIONS
        )
    except Exception as e:
        print(f"[VIEW-ANALYSIS] ERROR: {type(e).__name__}: {str(e)}")
        flash("Error loading analysis. Please try again.", "error")
        return redirect(url_for('dashboard'))


@app.route('/about')
def about():
    """About page - project description and features"""
    return render_template('about.html')


@app.route('/change-password', methods=['GET', 'POST'])
@limiter.limit("5 per minute")
@login_required
def change_password():
    """Change user password with security validation"""
    if request.method == 'POST':
        try:
            current_password = request.form.get('current_password', '').strip()
            new_password = request.form.get('new_password', '').strip()
            confirm_password = request.form.get('confirm_password', '').strip()
            
            # Get user
            user = User.query.get(session['user_id'])
            if not user:
                flash("User not found", "error")
                return redirect(url_for('login'))
            
            # Validate current password
            if not user.check_password(current_password):
                flash("❌ Current password is incorrect", "error")
                return redirect(url_for('change_password'))
            
            # Validate new password
            if not new_password or not confirm_password:
                flash("All fields are required", "error")
                return redirect(url_for('change_password'))
            
            if new_password != confirm_password:
                flash("❌ New passwords do not match", "error")
                return redirect(url_for('change_password'))
            
            if new_password == current_password:
                flash("⚠️ New password must be different from current password", "error")
                return redirect(url_for('change_password'))
            
            # Check password strength
            strength = validate_password_strength(new_password)
            if strength['strength'] == 'weak':
                flash(f"❌ Weak password. {' '.join(strength['warnings'])}", "error")
                return redirect(url_for('change_password'))
            
            # Update password
            user.set_password(new_password)
            db.session.commit()
            
            flash("✅ Password changed successfully! Please login again.", "success")
            session.clear()
            return redirect(url_for('login'))
        
        except Exception as e:
            print(f"[CHANGE_PASSWORD] ERROR: {type(e).__name__}: {str(e)}")
            flash("Error changing password. Please try again.", "error")
            return redirect(url_for('change_password'))
    
    return render_template('change_password.html')


@app.route('/api/check-password-strength', methods=['POST'])
def check_password_strength():
    """API endpoint to check password strength in real-time"""
    try:
        data = request.get_json()
        password = data.get('password', '')
        
        if not password:
            return jsonify({"strength": "weak", "score": 0, "warnings": ["Password cannot be empty"]}), 400
        
        result = validate_password_strength(password)
        return jsonify(result), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/user-stats')
@login_required
def get_user_stats():
    """API endpoint to get user statistics"""
    try:
        user = User.query.get(session['user_id'])
        analyses = SkillAnalysis.query.filter_by(user_id=user.id).all()
        
        total_analyses = len(analyses)
        avg_match = sum(a.match_percentage for a in analyses) / total_analyses if analyses else 0
        best_match = max((a.match_percentage for a in analyses), default=0)
        
        return jsonify({
            "success": True,
            "total_analyses": total_analyses,
            "avg_match_percentage": round(avg_match, 2),
            "best_match_percentage": round(best_match, 2)
        }), 200
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


# ========== ERROR HANDLERS ==========

@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404

@app.errorhandler(500)
def server_error(e):
    return jsonify({"success": False, "message": "Server error"}), 500


@app.errorhandler(429)
def ratelimit_handler(e):
    """Custom handler for rate limiting"""
    # If the rate limit is on the login route, redirect to locked page
    if request.path == '/login':
        return redirect(url_for('login_locked'))
    
    # Return HTTP error page for other routes
    return render_template('429.html', limit_info=str(e.description)), 429


# ========== JOB & MARKET API ENDPOINTS ==========

@app.route('/api/job-roles')
def get_job_roles():
    """Get all available job roles"""
    from data import JOB_ROLES
    roles = list(JOB_ROLES.keys())
    return jsonify({
        "success": True,
        "roles": roles,
        "count": len(roles)
    }), 200


@app.route('/api/job-role/<role>')
def get_job_role_details(role):
    """Get detailed information about a specific job role"""
    from data import JOB_ROLES
    
    if role not in JOB_ROLES:
        return jsonify({
            "success": False,
            "message": f"Job role '{role}' not found"
        }), 404
    
    role_data = JOB_ROLES[role]
    return jsonify({
        "success": True,
        "role": role,
        "data": role_data
    }), 200


@app.route('/api/skills')
def get_all_skills():
    """Get list of all available skills from all job roles"""
    try:
        all_skills = set()
        for role_data in JOB_ROLES.values():
            # Skills are now stored as a list, not a comma-separated string
            skills_list = role_data.get('skills', [])
            for skill in skills_list:
                s = skill.strip()
                if s:
                    all_skills.add(s)
        return jsonify({
            "success": True,
            "skills": sorted(list(all_skills))
        }), 200
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


@app.route('/api/courses-by-skill/<skill>')
def get_courses_by_skill(skill):
    """Get courses for a specific skill"""
    try:
        from data import COURSES
        
        # Try exact match first
        if skill in COURSES:
            courses = COURSES[skill]
            return jsonify({
                "success": True,
                "skill": skill,
                "count": len(courses),
                "courses": courses
            }), 200
        
        # Try case-insensitive match
        for key in COURSES.keys():
            if key.lower() == skill.lower():
                courses = COURSES[key]
                return jsonify({
                    "success": True,
                    "skill": key,
                    "count": len(courses),
                    "courses": courses
                }), 200
        
        return jsonify({
            "success": False,
            "message": f"No courses found for skill '{skill}'"
        }), 404
    except Exception as e:
        return jsonify({
            "success": False,
            "message": str(e)
        }), 500


# ========== API ENDPOINTS FOR COURSES DATA ==========

@app.route('/api/courses')
def api_courses():
    """API endpoint to get all courses data"""
    try:
        return jsonify({
            "success": True,
            "courses": COURSES,
            "total_courses": len(COURSES)
        }), 200
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


# ========== DASHBOARD CHART DATA ENDPOINTS ==========

@app.route('/api/chart-data')
def get_chart_data():
    """API endpoint to get data for dashboard charts"""
    if 'user_id' not in session:
        return jsonify({"success": False, "message": "Not logged in"}), 401
    
    user_id = session['user_id']
    analyses = SkillAnalysis.query.filter_by(user_id=user_id).order_by(SkillAnalysis.created_at).all()
    
    if not analyses:
        return jsonify({
            "success": True,
            "match_scores": {"dates": [], "scores": []},
            "role_distribution": {},
            "stats": {
                "total_analyses": 0,
                "avg_match": 0,
                "best_match": 0,
                "in_progress_count": 0
            }
        }), 200
    
    # Prepare match scores over time
    dates = [a.created_at.strftime('%b %d') for a in analyses]
    scores = [a.match_percentage for a in analyses]
    
    # Prepare role distribution
    role_distribution = {}
    for analysis in analyses:
        role = analysis.job_role
        if role not in role_distribution:
            role_distribution[role] = 0
        role_distribution[role] += 1
    
    # Calculate statistics
    total_analyses = len(analyses)
    avg_match = sum(a.match_percentage for a in analyses) / total_analyses
    best_match = max(a.match_percentage for a in analyses)
    in_progress_count = sum(1 for a in analyses if a.match_percentage < 70)
    
    return jsonify({
        "success": True,
        "match_scores": {"dates": dates, "scores": scores},
        "role_distribution": role_distribution,
        "stats": {
            "total_analyses": total_analyses,
            "avg_match": round(avg_match, 1),
            "best_match": round(best_match, 1),
            "in_progress_count": in_progress_count
        }
    }), 200



# ========== RUN APP ==========

if __name__ == '__main__':
    print("Starting AI Skill Analyzer...")
    print("Visit: http://localhost:5000")
    
    # Get port from environment or use default
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_ENV') == 'development'
    
    # Use localhost for development, 0.0.0.0 for production (Render)
    host = '127.0.0.1' if os.environ.get('FLASK_ENV') == 'development' else '0.0.0.0'
    
    app.run(
        debug=debug,              # Auto-reload only in development
        host=host,                # Localhost in dev, all addresses in prod
        port=port                 # Port from environment or 5000
    )