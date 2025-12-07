#!/usr/bin/env python3
"""
Kiro Week 2 Challenge - Submission Verification Script
Quick verification of all critical requirements.
"""

import json
import subprocess
import sys
from pathlib import Path

print("\n" + "="*80)
print("  KIRO WEEK 2 CHALLENGE - SUBMISSION VERIFICATION")
print("="*80)

all_checks_passed = True

# 1. Check .kiro folder
print("\n1. Checking .kiro folder...")
if Path(".kiro/metadata.json").exists():
    print("   ✅ .kiro/metadata.json exists")
    try:
        with open(".kiro/metadata.json") as f:
            metadata = json.load(f)
        required = ['project', 'author', 'week', 'challenge', 'description', 'kiro_used', 'version', 'date']
        missing = [k for k in required if k not in metadata]
        if missing:
            print(f"   ❌ Missing keys in metadata: {missing}")
            all_checks_passed = False
        else:
            print("   ✅ All required metadata keys present")
    except Exception as e:
        print(f"   ❌ Error reading metadata: {e}")
        all_checks_passed = False
else:
    print("   ❌ .kiro/metadata.json NOT FOUND")
    all_checks_passed = False

if Path(".kiro/how_to_run.txt").exists():
    print("   ✅ .kiro/how_to_run.txt exists")
else:
    print("   ❌ .kiro/how_to_run.txt NOT FOUND")
    all_checks_passed = False

# 2. Check main.py runs
print("\n2. Testing main.py...")
try:
    result = subprocess.run([sys.executable, "main.py", "--help"], 
                          capture_output=True, text=True, timeout=10)
    if result.returncode == 0:
        print("   ✅ main.py --help works")
        required_flags = ['--source', '--dry-run', '--apply', '--rename', '--undo']
        for flag in required_flags:
            if flag in result.stdout:
                print(f"   ✅ {flag} documented")
            else:
                print(f"   ❌ {flag} NOT found in help")
                all_checks_passed = False
    else:
        print("   ❌ main.py --help failed")
        all_checks_passed = False
except Exception as e:
    print(f"   ❌ Error running main.py: {e}")
    all_checks_passed = False

# 3. Check version
print("\n3. Testing --version...")
try:
    result = subprocess.run([sys.executable, "main.py", "--version"],
                          capture_output=True, text=True, timeout=10)
    if result.returncode == 0:
        print(f"   ✅ Version: {result.stdout.strip()}")
    else:
        print("   ❌ --version failed")
        all_checks_passed = False
except Exception as e:
    print(f"   ❌ Error: {e}")
    all_checks_passed = False

# 4. Check .gitignore
print("\n4. Checking .gitignore...")
if Path(".gitignore").exists():
    content = Path(".gitignore").read_text(encoding='utf-8', errors='ignore')
    if "venv/" in content:
        print("   ✅ .gitignore has venv/")
    else:
        print("   ⚠️  .gitignore missing venv/")
    
    if "__pycache__/" in content:
        print("   ✅ .gitignore has __pycache__/")
    else:
        print("   ⚠️  .gitignore missing __pycache__/")
    
    # Make sure .kiro is NOT ignored
    if ".kiro" in content and not "# .kiro" in content:
        print("   ❌ .kiro is in .gitignore - IT SHOULD NOT BE!")
        all_checks_passed = False
    else:
        print("   ✅ .kiro is NOT being ignored")
else:
    print("   ❌ .gitignore NOT FOUND")
    all_checks_passed = False

# 5. Check demo screenshot
print("\n5. Checking demo screenshot...")
demo = Path("demos/demo_screenshot.png")
if demo.exists():
    size_mb = demo.stat().st_size / (1024 * 1024)
    if size_mb < 5:
        print(f"   ✅ demo_screenshot.png exists ({size_mb:.2f} MB)")
    else:
        print(f"   ❌ demo_screenshot.png too large ({size_mb:.2f} MB)")
        all_checks_passed = False
else:
    print("   ❌ demos/demo_screenshot.png NOT FOUND")
    all_checks_passed = False

# 6. Check tests
print("\n6. Checking test files...")
if Path("tests/test_organizer.py").exists():
    print("   ✅ tests/test_organizer.py exists")
else:
    print("   ❌ tests/test_organizer.py NOT FOUND")
    all_checks_passed = False

if Path("tests/test_renamer.py").exists():
    print("   ✅ tests/test_renamer.py exists")
else:
    print("   ❌ tests/test_renamer.py NOT FOUND")
    all_checks_passed = False

# 7. Run pytest
print("\n7. Running tests...")
try:
    result = subprocess.run([sys.executable, "-m", "pytest", "-q", "tests/"],
                          capture_output=True, text=True, timeout=60)
    if result.returncode == 0:
        print("   ✅ All tests passed")
        print(f"      {result.stdout.strip().split()[0]}")
    else:
        print("   ❌ Some tests failed")
        print(f"      {result.stdout[:200]}")
        all_checks_passed = False
except Exception as e:
    print(f"   ⚠️  Could not run pytest: {e}")

# 8. Check README
print("\n8. Checking documentation...")
if Path("README.md").exists():
    print("   ✅ README.md exists")
else:
    print("   ❌ README.md NOT FOUND")
    all_checks_passed = False

if Path("requirements.txt").exists():
    print("   ✅ requirements.txt exists")
else:
    print("   ❌ requirements.txt NOT FOUND")
    all_checks_passed = False

if Path("LICENSE").exists():
    print("   ✅ LICENSE exists")
else:
    print("   ⚠️  LICENSE not found")

# 9. Check project structure
print("\n9. Checking project structure...")
required_dirs = ["src", "tests", "config", ".kiro"]
for dir_name in required_dirs:
    if Path(dir_name).is_dir():
        print(f"   ✅ {dir_name}/ directory exists")
    else:
        print(f"   ❌ {dir_name}/ directory NOT FOUND")
        all_checks_passed = False

required_files = ["main.py", "src/organizer.py", "src/renamer.py", "src/manifest.py", "src/utils.py"]
for file_name in required_files:
    if Path(file_name).is_file():
        print(f"   ✅ {file_name} exists")
    else:
        print(f"   ❌ {file_name} NOT FOUND")
        all_checks_passed = False

# Final summary
print("\n" + "="*80)
if all_checks_passed:
    print("✅ ALL CRITICAL CHECKS PASSED - READY FOR SUBMISSION!")
    print("="*80)
    sys.exit(0)
else:
    print("❌ SOME CHECKS FAILED - PLEASE FIX BEFORE SUBMITTING")
    print("="*80)
    sys.exit(1)
