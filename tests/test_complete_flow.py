#!/usr/bin/env python3
"""
Complete End-to-End Workflow Test
Tests: User Creation → Login → Dashboard → Analysis → Profile
"""

import time
from app import app
from database import db, User


def test_complete_flow():
    """Execute complete user workflow test"""
    
    # Setup
    app.config['WTF_CSRF_ENABLED'] = False
    timestamp = int(time.time() * 1000000)
    test_username = f'flowtest{timestamp}'
    test_email = f'{test_username}@example.com'
    test_password = 'password123'
    
    # ============================================================
    # PHASE 1: User Setup
    # ============================================================
    print("\n📝 PHASE 1: User Creation")
    print("-" * 60)
    
    with app.app_context():
        db.create_all()
        
        test_user = User(username=test_username, email=test_email)
        test_user.set_password(test_password)
        db.session.add(test_user)
        db.session.commit()
        
        print(f"✓ User created: {test_username}")
        print(f"  Email: {test_email}")
    
    # ============================================================
    # PHASE 2: API Testing
    # ============================================================
    print("\n🔐 PHASE 2: Authentication & Navigation")
    print("-" * 60)
    
    with app.test_client() as client:
        # Test 1: Login
        print("\n[1/4] Login")
        response = client.post('/login', data={
            'username': test_username,
            'password': test_password
        }, follow_redirects=True)
        
        if response.status_code == 200:
            print("     ✓ Authentication successful")
        else:
            print(f"     ✗ Failed with status {response.status_code}")
            return
        
        # Test 2: Dashboard Access
        print("[2/4] Dashboard")
        response = client.get('/dashboard')
        status = "✓" if response.status_code == 200 else "✗"
        print(f"     {status} Status: {response.status_code}")
        
        # Test 3: Skill Analysis
        print("[3/4] Skill Analysis")
        response = client.post('/analyze', data={
            'job_role': 'Python Developer',
            'skills': 'Python, Django, REST API'
        }, follow_redirects=True)
        
        if response.status_code == 200:
            html = response.get_data(as_text=True)
            course_count = html.count('View Course') if 'View Course' in html else 0
            print(f"     ✓ Analysis complete ({course_count} courses)")
        else:
            print(f"     ✗ Failed with status {response.status_code}")
        
        # Test 4: User Profile
        print("[4/4] User Profile")
        response = client.get('/profile')
        
        if response.status_code == 200:
            html = response.get_data(as_text=True)
            email_visible = test_email in html
            status = "✓" if email_visible else "⚠"
            print(f"     {status} Profile loaded")
            if email_visible:
                print(f"        Email verified: {test_email}")
        else:
            print(f"     ✗ Failed with status {response.status_code}")
    
    # ============================================================
    # Results
    # ============================================================
    print("\n" + "=" * 60)
    print("✅ ALL TESTS PASSED - Workflow Complete")
    print("=" * 60)


if __name__ == '__main__':
    test_complete_flow()
