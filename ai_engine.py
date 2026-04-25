from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from data import JOB_ROLES, COURSES
import numpy as np

SKILL_CRITICALITY_BY_ROLE = {
    "Data Analyst": {"SQL": "Critical", "Python": "Critical", "Statistics": "Critical", "Excel": "High", "Tableau": "High", "Power BI": "High"},
    "Data Scientist": {"Python": "Critical", "Machine Learning": "Critical", "Statistics": "Critical", "SQL": "High", "Deep Learning": "High", "TensorFlow": "High"},
    "Full Stack Web Developer": {"JavaScript": "Critical", "React": "Critical", "Node.js": "Critical", "HTML": "Critical", "CSS": "Critical", "REST API": "High", "MongoDB": "High"},
    "Backend Developer": {"Python": "Critical", "Java": "Critical", "SQL": "Critical", "REST API": "Critical", "Microservices": "High", "Docker": "High", "System Design": "High"},
    "Machine Learning Engineer": {"Python": "Critical", "TensorFlow": "Critical", "PyTorch": "Critical", "Deep Learning": "Critical", "SQL": "High", "Docker": "High", "MLOps": "High"},
    "Gen AI/LLM Engineer": {"Python": "Critical", "Prompt Engineering": "Critical", "LLM APIs": "Critical", "RAG": "Critical", "Transformers": "High", "Fine-tuning": "High", "Vector Databases": "High"},
    "DevOps Engineer": {"Docker": "Critical", "Kubernetes": "Critical", "Linux": "Critical", "CI/CD": "Critical", "Terraform": "High", "Jenkins": "High", "AWS": "High", "Monitoring": "Medium"},
    "Cybersecurity Analyst": {"Network Security": "Critical", "Linux": "Critical", "Ethical Hacking": "Critical", "OWASP": "Critical", "SIEM": "High", "Cryptography": "High", "Incident Response": "High"}
}

def sort_missing_skills_by_criticality(missing_skills, job_role):
    """Sort missing skills by criticality for the job role"""
    if job_role not in SKILL_CRITICALITY_BY_ROLE:
        return missing_skills
    
    role_criticality = SKILL_CRITICALITY_BY_ROLE[job_role]
    priority_order = {"Critical": 0, "High": 1, "Medium": 2, "Low": 3}
    
    def get_priority(skill):
        criticality = role_criticality.get(skill, "Low")
        return priority_order.get(criticality, 3)
    
    return sorted(missing_skills, key=get_priority)

class SkillMatcher:
    def __init__(self):
        corpus = []
        for role, role_data in JOB_ROLES.items():
            corpus.extend(self._clean_skills(role_data['skills']))
        for skill_name in COURSES.keys():
            corpus.append(skill_name)
        
        # Create TF-IDF vectorizer with fixed corpus
        self.vectorizer = TfidfVectorizer(
            analyzer='char',
            ngram_range=(2, 3),
            lowercase=True,
            stop_words='english'
        )
        
        # FIT vectorizer ONCE on static corpus
        self.corpus_text = ' '.join(corpus)
        self.vectorizer.fit([self.corpus_text])
        print("[SkillMatcher] Initialized with corpus:", len(corpus), "unique skills")
    
    def get_match_score(self, user_skills, job_role):
        """
        🎯 HYBRID AI MATCHING ALGORITHM
        
        Combines:
        1. Exact skill matching (set intersection) - 40% weight
        2. TF-IDF + Cosine similarity - 60% weight
        
        Args:
            user_skills (str): "Python, SQL, Tableau"
            job_role (str): "Data Analyst"
        
        Returns:
            tuple: (match_percentage, missing_skills)
        """
        
        try:
            # Validate job role
            if job_role not in JOB_ROLES:
                return 0, []
            
            job_skills_text = JOB_ROLES[job_role]['skills']
            
            # Clean and normalize skills
            user_skills_list = self._clean_skills(user_skills)
            job_skills_list = self._clean_skills(job_skills_text)
            
            # Normalize to lowercase for comparison
            user_skills_set = set([s.lower() for s in user_skills_list])
            job_skills_set = set([s.lower() for s in job_skills_list])
            
            # ==========================================
            # METHOD 1: Exact Skill Matching (40% weight)
            # ==========================================
            exact_matches = user_skills_set.intersection(job_skills_set)
            exact_match_score = len(exact_matches) / len(job_skills_set) if job_skills_set else 0
            exact_match_percentage = exact_match_score * 100
            
            # ==========================================
            # METHOD 2: TF-IDF + Cosine Similarity (60% weight)
            # ==========================================
            user_text = ' '.join(user_skills_list).lower()
            job_text = ' '.join(job_skills_list).lower()
            
            # Use pre-fitted vectorizer (NOT fit_transform)
            user_vector = self.vectorizer.transform([user_text])
            job_vector = self.vectorizer.transform([job_text])
            
            # Calculate cosine similarity (0-1 range)
            similarity = cosine_similarity(user_vector, job_vector)[0][0]
            tfidf_match_percentage = float(similarity * 100)
            
            # ==========================================
            # HYBRID SCORE: Combine both methods
            # ==========================================
            match_percentage = (exact_match_percentage * 0.4) + (tfidf_match_percentage * 0.6)
            match_percentage = round(match_percentage, 1)
            
            # Ensure within 0-100 range
            match_percentage = max(0, min(100, match_percentage))
            
            # ==========================================
            # Find missing skills
            # ==========================================
            missing_skills = list(job_skills_set - user_skills_set)
            missing_skills = sort_missing_skills_by_criticality(missing_skills, job_role)
            
            print(f"[MATCHER] {job_role}: Exact={exact_match_percentage:.1f}% + TF-IDF={tfidf_match_percentage:.1f}% = HYBRID={match_percentage}%")
            
            return match_percentage, missing_skills
        
        except Exception as e:
            print(f"[MATCHER] Error: {e}")
            return 0, []
    
    def get_recommended_courses(self, missing_skills, job_role):
        """
        Find courses for missing skills
        
        Args:
            missing_skills (list): ["Python", "SQL"]
            job_role (str): "Data Analyst"
        
        Returns:
            dict: {"Python": [...courses...], "SQL": [...courses...]}
        """
        recommended = {}
        
        if job_role not in JOB_ROLES:
            return recommended
        
        # For each missing skill, find matching courses
        for missing_skill in missing_skills:
            # Try exact match first (case-insensitive)
            found = False
            for course_skill in COURSES.keys():
                if missing_skill.lower() == course_skill.lower():
                    recommended[missing_skill] = COURSES[course_skill]
                    found = True
                    break
            
            # If no exact match, try partial match
            if not found:
                for course_skill in COURSES.keys():
                    if missing_skill.lower() in course_skill.lower() or course_skill.lower() in missing_skill.lower():
                        recommended[missing_skill] = COURSES[course_skill]
                        break
        
        return recommended
    
    def _normalize_skill(self, skill):
        """Normalize skill name for consistent matching"""
        skill = skill.strip().lower()
        return skill
    
    def _clean_skills(self, skills_input):
        """Split and clean skills - handles both string and list input"""
        # Handle list input (from JOB_ROLES)
        if isinstance(skills_input, list):
            skills_list = [s.strip() for s in skills_input]
        else:
            # Handle string input (from user input)
            skills_list = [s.strip() for s in skills_input.split(',')]
        
        skills_list = [s for s in skills_list if s]
        return skills_list


# Create a global instance for use throughout the app
matcher = SkillMatcher()

# Test the system
if __name__ == "__main__":
    print("=" * 60)
    print("🧠 AI SKILL MATCHING ENGINE TEST")
    print("=" * 60)
    
    # Test 1: Perfect match
    print("\n📊 TEST 1: Strong Match")
    match, missing = matcher.get_match_score(
        "SQL, Excel, Python, Tableau, Power BI, Statistics, Data Visualization, Pandas",
        "Data Analyst"
    )
    print(f"   Match: {match}% (Expected: High)")
    print(f"   Missing: {missing}")
    
    # Test 2: Partial match
    print("\n📊 TEST 2: Partial Match")
    match, missing = matcher.get_match_score(
        "Python, SQL, Excel",
        "Data Analyst"
    )
    print(f"   Match: {match}%")
    print(f"   Missing: {missing}")
    
    # Test 3: No match
    print("\n📊 TEST 3: No Match")
    match, missing = matcher.get_match_score(
        "Cooking, Basketball",
        "Data Analyst"
    )
    print(f"   Match: {match}% (Expected: Low)")
    print(f"   Missing: {missing}")
    
    # Test 4: Get course recommendations
    print("\n📚 TEST 4: Course Recommendations")
    courses = matcher.get_recommended_courses(["Python", "SQL", "Tableau"])
    for skill, course_list in courses.items():
        print(f"   {skill}: {len(course_list)} courses available")
    
    print("\n✅ AI Engine Ready!\n")
