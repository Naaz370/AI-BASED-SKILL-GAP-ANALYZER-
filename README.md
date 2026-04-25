# AI Skill Analyzer - Production Ready Full Stack Application

A complete full-stack web application that analyzes technical skills using Machine Learning, matches them against real job market requirements, and provides personalized learning recommendations.

## Overview

- Skill Analysis: Input your skills and get match percentage for any job role
- ML Engine: TF-IDF + Cosine Similarity algorithm (40% exact + 60% fuzzy matching)
- Job Roles: 8 different career paths (Data Analyst, Data Scientist, ML Engineer, DevOps, etc.)
- Course Recommendations: 150+ verified courses from legitimate platforms (Udemy, Coursera, YouTube)
- User Dashboard: Track analysis history with charts and statistics
- Security: PBKDF2 hashing, CSRF protection, rate limiting
- APIs: 10 RESTful JSON endpoints for programmatic access
- Responsive Design: Works on desktop, tablet, and mobile devices

## Tech Stack

### Backend
- Flask 3.1+ - Web framework
- SQLAlchemy 2.0+ - ORM for database
- Scikit-learn - Machine Learning (TF-IDF vectorization)
- Werkzeug - Password hashing (100K iterations)
- Flask-Limiter - Rate limiting
- Flask-WTF - CSRF protection

### Frontend
- Jinja2 - Template engine
- HTML5 - Semantic markup
- CSS3 - Mobile-first responsive design
- JavaScript (ES6+) - Interactive features
- Chart.js - Data visualization

### Database
- SQLite - Development environment
- PostgreSQL - Production (Render.com)

## Project Structure

```
ai-skill-analyzer/
├── app.py                  # Main Flask app (700+ lines)
├── database.py            # SQLAlchemy models
├── data.py               # Data loading and validation
├── ai_engine.py          # ML matching engine
├── requirements.txt      # Dependencies
├── .env.example         # Environment template
├── .gitignore          # Git ignore rules
│
├── data/
│   └── courses.csv     # 150+ courses
│
├── templates/          # 11 HTML templates
│   ├── base.html
│   ├── landing.html
│   ├── analyzer.html
│   ├── results.html
│   ├── dashboard.html
│   ├── profile.html
│   ├── login.html
│   ├── register.html
│   ├── change_password.html
│   ├── 404.html
│   └── 429.html
│
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       ├── script.js
│       └── theme.js
│
├── tests/
│   └── test files
│
└── docs/               # Documentation
```

## Installation & Setup

### Prerequisites
- Python 3.8 or higher
- pip package manager
- Git

### Local Development

1. Clone the repository:
```bash
git clone https://github.com/yourusername/ai-skill-analyzer.git
cd ai-skill-analyzer
```

2. Create a virtual environment:
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Create .env file:
```bash
cp .env.example .env
```

5. Run the application:
```bash
python app.py
```

6. Open your browser:
```
http://localhost:5000
```

## Features

### User Authentication
- Secure registration with password strength validation
- Login with session management
- Password change functionality
- Account security with PBKDF2 hashing

### Skill Analysis
- Input your technical skills
- Select target job role
- Get instant match percentage
- View missing skills and recommendations

### Dashboard
- View all past analyses
- Track progress over time
- Filter by job role
- Visual charts and statistics

### Course Recommendations
- Personalized recommendations based on missing skills
- Multiple learning resources per skill
- Free and paid options
- Links to verified platforms (Udemy, Coursera, DataCamp)

### Job Roles & Market Data
- View 8 different job roles with requirements
- See current salary ranges (Entry/Mid/Senior levels)
- Check job demand levels (Critical/Very High/High)
- Access market insights and trends
- API endpoints for job role data

### Market Insights
- Current market trends by skill
- Real salary ranges by role and experience
- Skills demand levels (Critical/High)
- Top companies hiring for each role
- Growth rates for different roles

## API Endpoints

### Public APIs
- GET /api/job-roles - All 8 available job roles
- GET /api/job-role/<role> - Details for specific role
- GET /api/skills - All 52+ skills in database
- GET /api/courses-by-skill/<skill> - Courses for a skill

### Protected APIs (Login Required)
- GET /api/history - User analysis history
- GET /api/user-stats - User statistics
- GET /api/chart-data - Chart data for dashboard

## Testing

Run tests:
```bash
python -m pytest tests/
```

Run validation tests:
```bash
python test_validation.py
```

## Security Features

- PBKDF2 password hashing with 100K iterations
- CSRF token protection on all forms
- Rate limiting (5 logins/3 min, 10 analyses/min)
- Input sanitization and XSS prevention
- Secure session cookies (HTTPOnly, SameSite)
- SQL injection prevention via SQLAlchemy ORM
- Environment variable protection (.env)

## Deployment

### Deploy to Render.com (Recommended)

1. Push code to GitHub:
```bash
git add .
git commit -m "Production ready"
git push origin main
```

2. Go to https://render.com
3. Create new "Web Service"
4. Connect your GitHub repository
5. Configure:
   - Build command: pip install -r requirements.txt
   - Start command: gunicorn app:app
   - Add environment variables (.env values)
6. Deploy

Your app will be live at: https://your-app-name.onrender.com

### Deploy to Heroku

1. Install Heroku CLI
2. Run:
```bash
heroku login
heroku create your-app-name
git push heroku main
```

## License

MIT License - see LICENSE file for details

## Author

Your Name / Your GitHub

## Contact

Email: your.email@example.com
GitHub: https://github.com/yourusername
LinkedIn: https://linkedin.com/in/yourprofile
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment
```bash
# Copy example
cp .env.example .env

# Edit .env (set your Flask secret key)
```

### 5. Verify Setup
```bash
python -c "from data import COURSES, JOB_ROLES; print(f'Loaded {len(COURSES)} skill courses'); print(f'Loaded {len(JOB_ROLES)} job roles')"
```

Expected:
```
Loaded 52 skill courses
Loaded 8 job roles
```

---

## 💻 Running Locally

### Start Server
```bash
python app.py
```

Output:
```
Starting AI Skill Analyzer...
Visit: http://localhost:5000
```

### Access Pages
- **Home**: http://localhost:5000/
- **Dashboard**: http://localhost:5000/dashboard (login required)
- **Job Listings**: http://localhost:5000/job-listings
- **Profile**: http://localhost:5000/profile (login required)

---

## 📡 API Endpoints (10 Total)

### Public APIs (No Login Required)

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/job-roles` | GET | Get all 8 job roles |
| `/api/job-role/<role>` | GET | Get role details (skills, salary, demand) |
| `/api/jobs` | GET | Get filtered jobs (role, location, company) |
| `/api/courses-by-skill/<skill>` | GET | Get courses for a skill |

### Protected APIs (Login Required)

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/analyze` | POST | Analyze skills & job match (returns match %, courses) |
| `/api/history` | GET | Get user's analysis history |
| `/api/user-stats` | GET | Get user statistics (total analyses, avg match, best match) |

### Example Requests

```bash
# Get all job roles
curl http://localhost:5000/api/job-roles

# Get specific role details
curl http://localhost:5000/api/job-role/Data%20Analyst

# Get jobs filtered by role and location
curl "http://localhost:5000/api/jobs?role=Data%20Analyst&location=Bangalore"

# Get courses for Python skill
curl http://localhost:5000/api/courses-by-skill/Python
```

---

## 🧠 Machine Learning Engine

### Algorithm: Hybrid Matching

**Component 1: Exact Matching (40% weight)**
- Compare user skills with job requirements
- Count matches: `matched / total_required`
- Convert to percentage

**Component 2: TF-IDF + Cosine Similarity (60% weight)**
- Uses scikit-learn TF-IDF Vectorizer
- Character n-grams (2,3) for fuzzy matching
- Handles typos and variations
- Cosine similarity formula: `cos(θ) = (A·B) / (|A||B|)`
- Range: 0.0 to 1.0, converted to 0-100%

**Final Score**: `(exact_match * 0.4) + (similarity * 0.6)`

### Example
```
User skills: "Python, SQL"
Job requires: "Python, SQL, Tableau, Statistics"

Exact match: 2/4 = 50%
Fuzzy match (TF-IDF): 85% (handles variations)
Final score: (50 * 0.4) + (85 * 0.6) = 20 + 51 = 71%
```

---

## 🔐 Security Features

✅ **Password Security**
- Minimum 8 characters
- Requires: uppercase, lowercase, numbers, special characters
- Werkzeug PBKDF2 hashing with 100,000 iterations
- Salt: 8 characters

✅ **CSRF Protection**
- Flask-WTF tokens on all forms
- Session-based validation
- Prevents cross-site attacks

✅ **Rate Limiting**
- `/register` & `/login`: 5 requests per minute
- `/analyze`: 10 requests per minute
- `/change-password`: 5 requests per minute
- Prevents brute force attacks

✅ **Session Security**
- HTTPOnly cookies
- 30-minute timeout
- Cleared on logout
- Regenerated on sensitive operations

---

## 📊 Features in Detail

### Skill Analysis Form
```
- Job Role Dropdown (8 roles)
- Skills Text Area (comma-separated)
- Submit Button
- Returns: Match %, missing skills, recommended courses
```

### Results Display
```
- Match score (animated circle chart)
- Your skills (green badges)
- Missing skills (blue badges sorted by criticality)
- Recommended courses (max 4, with links)
- Related job listings
```

### Dashboard for Logged-In Users
```
- Analysis history table
- Statistics cards (total, average, best)
- Trend chart (match scores over time)
- Role distribution pie chart
- Modal for detailed view
- CSV export functionality
```

### Job Listings Page
```
- Filter by: job role, location, company
- Shows: company, location, salary, required skills
- Direct links to company career pages
- Responsive layout
```

---

## 📚 Data Files

### courses.csv (150+ rows)
Columns:
- Skill (26 unique)
- Course Title
- Platform (Udemy, Coursera, DataCamp, YouTube, etc.)
- Type (Free/Paid)
- Duration (e.g., "20 hours")
- Difficulty (Beginner/Intermediate/Advanced)
- Rating (e.g., "4.8★")
- Link (verified HTTPS URLs)

### jobs.csv (50+ rows)
Columns:
- Job Role (8 roles from JOB_ROLES)
- Company (20+ companies)
- Location (Indian cities)
- Salary (INR) (e.g., "₹18L - ₹25L")
- Skills Required (comma-separated)
- Job Link (company career page)

**Quality Assurance**
- ✅ No broken links
- ✅ No duplicates
- ✅ All links verified working
- ✅ Realistic salaries
- ✅ Consistent formatting

---

## 🗄️ Database Schema

### User Table
```sql
CREATE TABLE user (
    id INTEGER PRIMARY KEY,
    username VARCHAR(20) UNIQUE NOT NULL,
    email VARCHAR(120) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    created_at DATETIME DEFAULT now(),
    updated_at DATETIME DEFAULT now()
);
```

### SkillAnalysis Table
```sql
CREATE TABLE skill_analysis (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES user(id),
    job_role VARCHAR(50) NOT NULL,
    user_skills TEXT,
    match_percentage DECIMAL(5,1) CHECK (match_percentage >= 0 AND <= 100),
    missing_skills TEXT,
    created_at DATETIME DEFAULT now(),
    updated_at DATETIME DEFAULT now()
);
```

---

## 🌍 Deployment to Render.com

### Prerequisites
- GitHub account with repo
- Render.com account (https://render.com)

### Step 1: Push to GitHub
```bassh
git add .
git commit -m "Final version for deployment"
git push origin main
```

**Ensure `.gitignore` has**:
```
.env
*.db
__pycache__/
venv/
instance/
```

### Step 2: Create Render Web Service
1. Log in to https://render.com
2. Click "New +" → "Web Service"
3. Connect GitHub repository
4. Configure:
   - Runtime: Python 3
   - Build: `pip install -r requirements.txt`
   - Start: `gunicorn app:app`
   - Port: 5000

### Step 3: Create PostgreSQL Database
1. Render Dashboard → "New +" → "PostgreSQL"
2. Render automatically adds DATABASE_URL to web service
3. Set additional env vars:
   ```
   FLASK_SECRET_KEY=<strong-random-key>
   FLASK_ENV=production
   ```

### Step 4: Deploy
```bash
git push origin main
# Render auto-deploys automatically
```

### Access Live App
```
https://ai-skill-analyzer.onrender.com
```

---

## ✅ Testing Checklist

### Authentication
- [ ] Register with valid credentials
- [ ] Login/logout works
- [ ] Weak passwords rejected
- [ ] Change password requires old password
- [ ] Session timeout after 30 minutes

### Skill Analysis  
- [ ] Analysis form accepts input
- [ ] Match % calculated (0-100)
- [ ] Missing skills identified
- [ ] Courses recommended (3-5 max)
- [ ] All links clickable and working

### Job Listings
- [ ] Page loads without errors
- [ ] Filters work (role, location, company)
- [ ] Combine filters work together
- [ ] Job links open company pages
- [ ] Responsive on mobile

### Dashboard
- [ ] History displays past analyses
- [ ] Statistics calculated correctly
- [ ] Charts render properly
- [ ] Modal opens for details
- [ ] CSV export works

### APIs
```bash
curl http://localhost:5000/api/job-roles
curl http://localhost:5000/api/career-trends
# (All should return 200 OK with JSON)
```

### Security
- [ ] CSRF tokens present on forms
- [ ] Rate limiting active (test rapid requests)
- [ ] Passwords hashed in DB (not plain text)
- [ ] No sensitive data in logs
- [ ] Session cookies secure

---

## 📋 Specifications (MCA Level)

### Machine Learning ✅
- TF-IDF vectorization with character n-grams
- Cosine similarity for fuzzy matching
- Hybrid algorithm (40% exact + 60% fuzzy)
- Handles misspellings and variations

### Database ✅
- SQLAlchemy ORM
- Two models: User, SkillAnalysis
- Relationships with cascade deletes
- Constraints on data types

### Security ✅
- PBKDF2 password hashing with 100K iterations
- CSRF tokens on all forms
- Rate limiting on sensitive endpoints
- Environment variables for secrets
- HTTPOnly secure cookies

### APIs ✅
- 10 RESTful endpoints
- JSON responses
- Proper error handling
- Authentication where required

### Frontend ✅
- Responsive HTML5/CSS3
- Mobile-first design
- Semantic markup
- Accessibility features
- Chart.js visualization

### Data ✅
- 150+ verified courses
- 50+ real job positions
- 26 core skills
- 8 job roles
- All links working

---

## 📄 Project Submission Checklist

- [x] Complete source code (all files)
- [x] Database models and migrations
- [x] Machine learning engine
- [x] API documentation
- [x]  Responsive UI templates
- [x] Data files (courses.csv, jobs.csv)
- [x] Environment configuration (.env.example)
- [x] Requirements file with versions
- [x] README with setup & deployment
- [x] Git repository
- [x] Live demo link
- [x] Testing documentation

---

## 🎓 College Submission

### Deliverables
1. **Source Code**: app.py (700+ lines), database.py, data.py, ai_engine.py
2. **Templates**: 11 HTML files with responsive design
3. **Data**: courses.csv, jobs.csv (verified, no duplicates)
4. **Documentation**: This README, .env.example
5. **Database**: SQLAlchemy models with relationships
6. **APIs**: 10 RESTful JSON endpoints
7. **Live Demo**: Deployed on Render.com
8. **GitHub**: Public repository with all code

### Project Features
✅ Authentication (registration, login, password change)  
✅ Skill analysis with ML-based matching  
✅ Personalized course recommendations  
✅ Job listings with advanced filters  
✅ User dashboard with analytics  
✅ RESTful APIs for programmatic access  
✅ Responsive web design  
✅ Production-ready security  
✅ Deployment to cloud platform  
✅ Complete documentation  

---

## 🚀 Quick Start (TL;DR)

```bash
# Setup
git clone <repo>
cd ai-skill-analyzer
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt
cp .env.example .env

# Run
python app.py

# Visit
http://localhost:5000
```

---

## 📞 Support

For questions or issues:
1. Check this README
2. Review API documentation above
3. Check database schema section
4. Verify environment variables

---

**Status**: ✅ **PRODUCTION READY**  
**Version**: 1.0.0  
**Last Updated**: April 2, 2026

---
| Cybersecurity Analyst | 8 | ₹8L - ₹12L | CRITICAL |

---

## 🧠 **How AI Matching Works**

### **Hybrid Algorithm (40% + 60%)**
```
Final Match % = (Exact Matches × 40%) + (TF-IDF Similarity × 60%)

Example:
Input: "Python, SQL, Excel"
Role: "Data Analyst" (SQL, Excel, Python, Tableau, Power BI, Statistics, Data Visualization, Pandas)

Exact Match: 3/8 = 37.5% → 37.5% × 0.4 = 15%
TF-IDF Similarity: 0.78 → 78% × 0.6 = 46.8%

FINAL = 15% + 46.8% = 61.8% ✓
```

### **Missing Skills Detection**
- Identifies gap skills
- Ranks by criticality (Critical > High > Medium > Low)
- Recommends courses for each

---

## 🔐 **Security Features**

✅ **CSRF Protection** - All forms have CSRF tokens  
✅ **Password Hashing** - Werkzeug.security with salt  
✅ **Rate Limiting**:
  - Auth: 5 requests/minute
  - Analysis: 10 requests/minute
✅ **Session Management** - Secure user sessions  
✅ **Password Strength**:
  - Length (8+ chars)
  - Character types (A-Z, a-z, 0-9, !@#$%^&*)
  - Breach detection (50+ weak passwords blocked)
  - Real-time strength meter
✅ **Error Pages**:
  - 404: Custom not found
  - 429: Rate limit (beautiful animated!)
  - 500: Server error

---

## 📝 **Test Credentials**

Create your own OR use:
```
Username: demo
Password: demo
```

---

## 🚀 **Production Deployment**

### **Deploy to Render (Easiest)**

1. Push to GitHub
2. Go to render.com → New Web Service
3. Connect repo
4. Add startCommand: `gunicorn app:app`
5. Set env vars:
   - `FLASK_SECRET_KEY=your-secret`
   - `DATABASE_URL=postgresql://...`
6. Deploy! ✨

### **Deploy to Heroku**

```bash
heroku login
heroku create your-app-name
git push heroku main
heroku open
```

### **Production Checklist**

- [ ] Change `SECRET_KEY` (don't use dev key!)
- [ ] Use PostgreSQL (not SQLite)
- [ ] Enable HTTPS
- [ ] Set `DEBUG=False`
- [ ] Use gunicorn/nginx
- [ ] Add error monitoring (Sentry)
- [ ] Setup backups

---

## 🎓 **For Viva/Presentation**

**Q: What's the matching algorithm?**
> TF-IDF vectorization (40% exact matches) + Cosine similarity (60%) for intelligent skill gap detection

**Q: How do you rank missing skills?**
> Priority matrix: each job role has skill criticality levels (Critical/High/Medium/Low) from knowledge base

**Q: Why TF-IDF + Cosine?**
> TF-IDF weights important terms, cosine similarity finds semantic closeness - perfect for domain matching

**Q: Security?**
> CSRF on all forms, passwords hashed with Werkzeug, rate limiting, sessions, and breach detection

**Q: Dataset?**
> 50 industry-relevant skills, 8 job roles, 150 verified courses (Udemy/Coursera/YouTube)

**Q: Database schema?**
> User (id, username, email, password_hash, created_at) + SkillAnalysis (id, user_id, job_role, user_skills, match_percentage, missing_skills, created_at, updated_at)

---

## 💻 **API Endpoints**

```
GET  /                       Dashboard
POST /register               Register
POST /login                  Login
GET  /logout                 Logout
POST /analyze                Skill analysis
GET  /dashboard              View history
GET  /profile                User profile
POST /change-password        Password change
GET  /api/history            History JSON
POST /api/check-password-strength  Strength check
```

---

## 🐛 **Troubleshooting**

**App crashes?**
```bash
pip install -r requirements.txt --force-reinstall
python app.py
```

**Port 5000 in use?**
```bash
# Windows
netstat -ano | findstr :5000

# Mac/Linux
lsof -i :5000
```

**Rate limited?** → Wait 1 minute (limits reset)

---

## 📊 **Features Summary**

| Feature | Status |
|---------|--------|
| TF-IDF Vectorization | ✅ |
| Cosine Similarity | ✅ |
| Exact Matching | ✅ |
| Hybrid Scoring | ✅ |
| Missing Skills Detection | ✅ |
| Course Recommendations | ✅ |
| User Authentication | ✅ |
| Password Hashing | ✅ |
| CSRF Protection | ✅ |
| Rate Limiting | ✅ |
| Session Management | ✅ |
| Password Strength Meter | ✅ |
| Beautiful Error Pages | ✅ |
| Analysis History | ✅ |
| Dashboard | ✅ |

---

## 🎉 **Status: PRODUCTION READY** ✅

Ready for: Demo • Viva • Portfolio • Deployment

---

Made with ❤️ | April 2026 | India

## Issues?

**Venv not working:** Check if it's activated (`(venv)` in terminal)

**Port 5000 busy:** Use `python app.py --port 5001`

**Database broken:** Delete `instance/database.db` and restart

## Demo

Username: `demo` | Password: `demo`

Or create an account (30 seconds)
