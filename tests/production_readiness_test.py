#!/usr/bin/env python3
"""FINAL COMPLETE SYSTEM TEST - Ready for Production"""

import time
from app import app
from database import db, User, SkillAnalysis
from data import JOB_ROLES, COURSES
import sys

def print_header(text):
    print("\n" + "="*70)
    print(f"  {text}")
    print("="*70)

def print_section(text):
    print(f"\n► {text}")
    print("-" * 70)

def print_result(text, status):
    symbol = "✅" if status else "❌"
    print(f"{symbol} {text}")

print_header("FINAL PRODUCTION READINESS TEST")

tests_passed = 0
tests_total = 0

# TEST 1: System Startup
print_section("TEST 1: System Initialization")
with app.app_context():
    db.create_all()
    tests_total += 1
    print_result("Database initialized", True)
    tests_passed += 1

# TEST 2: Data Loaded
print_section("TEST 2: Data Loading")
tests_total += 1
all_skills_loaded = len(COURSES) == 52
print_result(f"All {len(COURSES)} skills loaded", all_skills_loaded)
if all_skills_loaded:
    tests_passed += 1

tests_total += 1
total_courses = sum(len(c) for c in COURSES.values())
all_courses_loaded = total_courses == 209
print_result(f"All {total_courses} courses loaded", all_courses_loaded)
if all_courses_loaded:
    tests_passed += 1

# TEST 3: Job Roles
print_section("TEST 3: Job Roles Configuration")
tests_total += 1
all_roles = len(JOB_ROLES) == 8
print_result(f"All 8 job roles configured", all_roles)
if all_roles:
    tests_passed += 1
    for role in JOB_ROLES:
        print(f"   • {role}")

# TEST 4: Security Features
print_section("TEST 4: Security Configuration")

tests_total += 1
csrf_enabled = app.config['WTF_CSRF_ENABLED']
print_result("CSRF Protection enabled", csrf_enabled)
if csrf_enabled:
    tests_passed += 1

tests_total += 1
httponly = app.config.get('SESSION_COOKIE_HTTPONLY')
print_result("HTTPOnly Cookies enabled", httponly)
if httponly:
    tests_passed += 1

tests_total += 1
secure = app.config.get('SESSION_COOKIE_SECURE')
print_result("Secure Cookies enabled", secure)
if secure:
    tests_passed += 1

tests_total += 1
samesite = app.config.get('SESSION_COOKIE_SAMESITE') == 'Lax'
print_result("SameSite Policy configured", samesite)
if samesite:
    tests_passed += 1

# TEST 5: Password Validation
print_section("TEST 5: Password Validation (Bug Fix)")
from app import validate_password_strength

weak_pwd = validate_password_strength("short")
tests_total += 1
pwd_weak_correct = weak_pwd['strength'] == 'weak'
print_result("Short passwords marked as weak", pwd_weak_correct)
if pwd_weak_correct:
    tests_passed += 1

strong_pwd = validate_password_strength("MyPassword1!")
tests_total += 1
pwd_strong_correct = strong_pwd['strength'] == 'strong'
print_result("Strong passwords marked as strong", pwd_strong_correct)
if pwd_strong_correct:
    tests_passed += 1

# TEST 6: Input Sanitization
print_section("TEST 6: Input Sanitization (XSS Prevention)")
from app import sanitize_input

malicious = "<script>alert('xss')</script>"
sanitized = sanitize_input(malicious)
tests_total += 1
xss_prevented = '<script' not in sanitized.lower()
print_result("XSS payload safely sanitized", xss_prevented)
if xss_prevented:
    tests_passed += 1

# TEST 7: API Endpoints
print_section("TEST 7: API Endpoints")
with app.test_client() as client:
    endpoints = [
        ('GET', '/api/job-roles', 200),
        ('GET', '/api/courses', 200),
    ]
    
    for method, endpoint, expected_status in endpoints:
        tests_total += 1
        if method == 'GET':
            response = client.get(endpoint)
        status_ok = response.status_code == expected_status
        print_result(f"{method} {endpoint}", status_ok)
        if status_ok:
            tests_passed += 1

# TEST 8: Authentication Routes
print_section("TEST 8: Authentication Routes")
with app.test_client() as client:
    tests_total += 1
    resp = client.get('/login')
    login_accessible = resp.status_code == 200
    print_result("Login page accessible", login_accessible)
    if login_accessible:
        tests_passed += 1
    
    tests_total += 1
    resp = client.get('/register')
    register_accessible = resp.status_code == 200
    print_result("Register page accessible", register_accessible)
    if register_accessible:
        tests_passed += 1

# TEST 9: Database Operations
print_section("TEST 9: Database Operations")
with app.app_context():
    tests_total += 1
    demo_user = User.query.filter_by(username='demo').first()
    demo_exists = demo_user is not None
    print_result("Demo account exists", demo_exists)
    if demo_exists:
        tests_passed += 1

# TEST 10: Course Data Quality
print_section("TEST 10: Course Data Quality")

# Check skill coverage
from collections import defaultdict
import csv

skill_coverage = defaultdict(lambda: {'free': 0, 'paid': 0})
with open('data/courses.csv', 'r', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    for row in reader:
        skill = row['Skill'].strip()
        course_type = row['Type'].strip()
        if course_type.lower() == 'free':
            skill_coverage[skill]['free'] += 1
        else:
            skill_coverage[skill]['paid'] += 1

tests_total += 1
complete_coverage = all(
    s['free'] >= 2 and s['paid'] >= 2 
    for s in skill_coverage.values()
)
print_result("All 52 skills have 2+ FREE and 2+ PAID", complete_coverage)
if complete_coverage:
    tests_passed += 1

# SUMMARY
print_header("TEST SUMMARY")
pass_rate = (tests_passed / tests_total) * 100
print(f"\nTests Passed: {tests_passed}/{tests_total}")
print(f"Pass Rate: {pass_rate:.1f}%\n")

if tests_passed == tests_total:
    print("✅ ALL TESTS PASSED - SYSTEM READY FOR PRODUCTION")
    print("\n🚀 Next Steps:")
    print("  1. Run: python app.py")
    print("  2. Visit: http://localhost:5000")
    print("  3. Login with: demo / Demo@123")
    print("  4. Or register a new account")
    sys.exit(0)
else:
    print(f"❌ {tests_total - tests_passed} TEST(S) FAILED")
    sys.exit(1)
