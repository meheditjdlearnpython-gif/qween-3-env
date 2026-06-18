#!/usr/bin/env python3
"""Test script for BugHunter Pro modules"""

import sys

# Execute the module code up to class definitions
with open('bughunter-pro', 'r') as f:
    code = f.read()
    
# Find where main() is called and execute only up to class definitions
main_index = code.find('def main():')
if main_index > 0:
    exec(code[:main_index])
else:
    exec(code)

print('\n✓ All modules loaded successfully')

# Test AI Learning Model
ai = AILearningModel()
print(f'✓ AI Knowledge Base loaded with {len(ai.knowledge_base)} vulnerability types')

# Test Learning Platform  
lp = LearningPlatform()
print(f'✓ Learning curriculum loaded with {len(lp.curriculum["modules"])} modules')

# Test vulnerability patterns
print(f'✓ Vulnerability patterns loaded: {len(ai.patterns)} pattern categories')

# Display curriculum summary
print('\n--- LEARNING CURRICULUM SUMMARY ---')
for mod in lp.curriculum['modules']:
    print(f"\nModule {mod['id']}: {mod['title']}")
    print(f"  Topics: {len(mod['topics'])}")

# Test AI analysis
print('\n--- TESTING AI ANALYSIS ---')
test_response = """
<html>
<body>
Error: SQL syntax error near 'SELECT * FROM users WHERE id='
mysql_fetch_array() warning
</body>
</html>
"""

findings = ai.analyze_request("http://test.com?id=1'", test_response, {})
print(f'Test analysis found {len(findings)} potential issues')
for finding in findings:
    print(f"  • [{finding['severity']}] {finding['type']} - Confidence: {finding['confidence']*100:.0f}%")

# Generate sample learning report
print('\n--- SAMPLE LEARNING REPORT ---')
report = ai.generate_learning_report(findings)
print(report[:500] + '...' if len(report) > 500 else report)

print('\n✓ BugHunter Pro is ready for educational use!')
print('\n📚 To run the interactive tool: python3 bughunter-pro')
