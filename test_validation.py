"""Quick test script for skill validation - run and delete"""
from data import validate_skills

print("=" * 50)
print("SKILL VALIDATION TEST RESULTS")
print("=" * 50)

# Test 1: Mix of valid, invalid, and typos
print("\n📝 TEST 1: Typos + Invalid + Valid")
r = validate_skills("pythn, cooking, SQL, javscript, basketball")
print(f"   Valid:   {r['valid_skills']}")
print(f"   Invalid: {r['invalid_skills']}")
print(f"   Fixes:   {r['corrections']}")
print(f"   Clean:   '{r['cleaned_input']}'")

# Test 2: Duplicates
print("\n📝 TEST 2: Duplicates (sql, SQL, Sql, sql)")
r = validate_skills("sql, SQL, Sql, sql")
print(f"   Valid:   {r['valid_skills']}")
print(f"   Clean:   '{r['cleaned_input']}'")
print(f"   Dups removed: {4 - len(r['valid_skills'])}")

# Test 3: All invalid
print("\n📝 TEST 3: All Invalid (cooking, dancing)")
r = validate_skills("cooking, dancing, singing")
print(f"   Valid:   {r['valid_skills']}")
print(f"   Invalid: {r['invalid_skills']}")

# Test 4: All valid
print("\n📝 TEST 4: All Valid")
r = validate_skills("Python, Machine Learning, Docker, SQL, React")
print(f"   Valid:   {r['valid_skills']}")
print(f"   Invalid: {r['invalid_skills']}")

# Test 5: Typo corrections
print("\n📝 TEST 5: Typo Corrections")
r = validate_skills("pythn, javscript, machine lerning, docekr, teraform")
print(f"   Corrections: {r['corrections']}")
print(f"   Valid:   {r['valid_skills']}")

# Test 6: Empty input
print("\n📝 TEST 6: Empty Input")
r = validate_skills("")
print(f"   Valid:   {r['valid_skills']}")

print("\n✅ All tests complete!")
