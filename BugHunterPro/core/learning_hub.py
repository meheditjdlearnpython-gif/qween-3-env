#!/usr/bin/env python3
"""
Learning Hub Module - Educational Bug Bounty Curriculum
Comprehensive learning resources for bug bounty hunting
"""

import json
import os
from typing import Dict, List, Optional
from datetime import datetime

class LearningHub:
    """
    Educational hub for bug bounty learning and skill development
    """
    
    def __init__(self):
        self.curriculum_file = "data/curriculum.json"
        self.progress_file = "data/user_progress.json"
        self.vulnerability_db = "data/vulnerability_database.json"
        self._initialize_curriculum()
        
    def _initialize_curriculum(self):
        """Initialize the educational curriculum"""
        self.curriculum = {
            'modules': [
                {
                    'id': 1,
                    'title': 'Bug Bounty Fundamentals',
                    'topics': [
                        'What is Bug Bounty Hunting?',
                        'Ethics and Legal Considerations',
                        'Understanding Scope and Rules',
                        'Setting Up Your Environment',
                        'Report Writing Best Practices'
                    ],
                    'resources': [
                        'https://www.hackerone.com/hackers/bug-bounty-guide',
                        'https://bugcrowd.com/resources/attack-vectors/',
                        'https://yeswehack.com/learn'
                    ]
                },
                {
                    'id': 2,
                    'title': 'Reconnaissance Techniques',
                    'topics': [
                        'Subdomain Enumeration',
                        'DNS Analysis',
                        'Technology Stack Detection',
                        'Endpoint Discovery',
                        'Parameter Extraction',
                        'Content Discovery'
                    ],
                    'resources': [
                        'https://github.com/owasp-amass/amass',
                        'https://github.com/projectdiscovery/subfinder',
                        'https://github.com/tomnomnom/assetfinder'
                    ]
                },
                {
                    'id': 3,
                    'title': 'OWASP Top 10 Vulnerabilities',
                    'topics': [
                        'Injection Flaws (SQLi, Command Injection)',
                        'Broken Authentication',
                        'Sensitive Data Exposure',
                        'XML External Entities (XXE)',
                        'Broken Access Control',
                        'Security Misconfiguration',
                        'Cross-Site Scripting (XSS)',
                        'Insecure Deserialization',
                        'Using Components with Known Vulnerabilities',
                        'Insufficient Logging & Monitoring'
                    ],
                    'resources': [
                        'https://owasp.org/www-project-top-ten/',
                        'https://portswigger.net/web-security'
                    ]
                },
                {
                    'id': 4,
                    'title': 'Advanced Vulnerability Classes',
                    'topics': [
                        'Server-Side Request Forgery (SSRF)',
                        'Server-Side Template Injection (SSTI)',
                        'HTTP Request Smuggling',
                        'JWT Vulnerabilities',
                        'GraphQL Security',
                        'API Security',
                        'Race Conditions',
                        'Business Logic Flaws'
                    ],
                    'resources': [
                        'https://portswigger.net/web-security/all-labs',
                        'https://github.com/ticarpi/jwt_tool',
                        'https://github.com/swisskyrepo/GraphQLmap'
                    ]
                },
                {
                    'id': 5,
                    'title': 'Tools of the Trade',
                    'topics': [
                        'Burp Suite Professional',
                        'OWASP ZAP',
                        'Nuclei Templates',
                        'sqlmap for SQLi',
                        'XSStrike for XSS',
                        'ffuf/gobuster for fuzzing',
                        'nmap for network scanning'
                    ],
                    'resources': [
                        'https://portswigger.net/burp',
                        'https://zaproxy.org',
                        'https://github.com/projectdiscovery/nuclei'
                    ]
                },
                {
                    'id': 6,
                    'title': 'Practice Labs',
                    'topics': [
                        'PortSwigger Web Security Academy',
                        'OWASP Juice Shop',
                        'DVWA (Damn Vulnerable Web App)',
                        'HackTheBox',
                        'TryHackMe',
                        'PentesterLab'
                    ],
                    'resources': [
                        'https://portswigger.net/web-security',
                        'https://github.com/juice-shop/juice-shop',
                        'https://github.com/digininja/DVWA'
                    ]
                }
            ],
            'vulnerability_cheatsheets': {
                'SQL Injection': {
                    'description': 'Injecting malicious SQL code into database queries',
                    'types': ['Error-based', 'Union-based', 'Boolean-blind', 'Time-based', 'Out-of-band'],
                    'detection': 'Input validation errors, unusual database behavior',
                    'prevention': 'Parameterized queries, input validation, least privilege',
                    'tools': ['sqlmap', 'Burp Suite']
                },
                'XSS': {
                    'description': 'Injecting malicious scripts into web pages',
                    'types': ['Reflected', 'Stored', 'DOM-based'],
                    'detection': 'Script execution, unexpected alerts',
                    'prevention': 'Output encoding, CSP headers, input validation',
                    'tools': ['XSStrike', 'Burp Suite']
                },
                'SSRF': {
                    'description': 'Forcing server to make requests to internal resources',
                    'types': ['Basic SSRF', 'Blind SSRF'],
                    'detection': 'Internal IP access, unexpected network behavior',
                    'prevention': 'URL validation, whitelist allowed domains, network segmentation',
                    'tools': ['Burp Suite', 'Custom scripts']
                },
                'Directory Traversal': {
                    'description': 'Accessing files outside intended directory',
                    'types': ['Local', 'Remote'],
                    'detection': 'Access to sensitive files (/etc/passwd, win.ini)',
                    'prevention': 'Input validation, chroot jails, proper file permissions',
                    'tools': ['Burp Suite', 'ffuf']
                },
                'IDOR': {
                    'description': 'Accessing unauthorized resources via object references',
                    'types': ['Horizontal', 'Vertical'],
                    'detection': 'Access to other users data by changing IDs',
                    'prevention': 'Proper authorization checks, unpredictable IDs',
                    'tools': ['Burp Suite', 'Manual testing']
                }
            }
        }
        
        # Save curriculum to file
        os.makedirs(os.path.dirname(self.curriculum_file), exist_ok=True)
        with open(self.curriculum_file, 'w') as f:
            json.dump(self.curriculum, f, indent=2)
    
    def display_curriculum(self):
        """Display the full curriculum"""
        print("\n" + "="*70)
        print("BUG BOUNTY LEARNING CURRICULUM")
        print("="*70)
        
        for module in self.curriculum['modules']:
            print(f"\n📚 Module {module['id']}: {module['title']}")
            print("-" * 50)
            for topic in module['topics']:
                print(f"  • {topic}")
            print("\n  Resources:")
            for resource in module['resources']:
                print(f"    → {resource}")
        
        print("\n" + "="*70)
    
    def get_vulnerability_info(self, vuln_name: str) -> Optional[Dict]:
        """Get information about a specific vulnerability"""
        cheatsheets = self.curriculum.get('vulnerability_cheatsheets', {})
        
        for name, info in cheatsheets.items():
            if vuln_name.lower() in name.lower():
                return info
        
        return None
    
    def display_vulnerability_database(self):
        """Display all vulnerability information"""
        print("\n" + "="*70)
        print("VULNERABILITY DATABASE")
        print("="*70)
        
        for vuln_name, info in self.curriculum['vulnerability_cheatsheets'].items():
            print(f"\n🔴 {vuln_name}")
            print("-" * 50)
            print(f"Description: {info['description']}")
            print(f"Types: {', '.join(info['types'])}")
            print(f"Detection: {info['detection']}")
            print(f"Prevention: {info['prevention']}")
            print(f"Tools: {', '.join(info['tools'])}")
        
        print("\n" + "="*70)
    
    def create_study_plan(self, days: int = 30) -> Dict:
        """Create a personalized study plan"""
        modules = self.curriculum['modules']
        days_per_module = max(1, days // len(modules))
        
        plan = {
            'duration_days': days,
            'start_date': datetime.now().strftime('%Y-%m-%d'),
            'schedule': []
        }
        
        current_day = 1
        for module in modules:
            module_plan = {
                'module_id': module['id'],
                'module_title': module['title'],
                'start_day': current_day,
                'end_day': current_day + days_per_module - 1,
                'topics': module['topics'],
                'resources': module['resources']
            }
            plan['schedule'].append(module_plan)
            current_day += days_per_module
        
        # Save plan
        with open(self.progress_file, 'w') as f:
            json.dump(plan, f, indent=2)
        
        return plan
    
    def display_study_plan(self, days: int = 30):
        """Display a study plan"""
        plan = self.create_study_plan(days)
        
        print("\n" + "="*70)
        print(f"{days}-DAY BUG BOUNTY STUDY PLAN")
        print("="*70)
        print(f"Start Date: {plan['start_date']}")
        print(f"Duration: {plan['duration_days']} days")
        print("="*70)
        
        for schedule in plan['schedule']:
            print(f"\n📅 Days {schedule['start_day']}-{schedule['end_day']}: {schedule['module_title']}")
            print("-" * 50)
            print("Topics to cover:")
            for topic in schedule['topics']:
                print(f"  ✓ {topic}")
        
        print("\n" + "="*70)
        print("💡 Tip: Practice on PortSwigger Academy and HTB while learning!")
        print("="*70)
    
    def get_learning_resources(self, topic: str = None) -> List[str]:
        """Get learning resources for a specific topic or all resources"""
        resources = set()
        
        for module in self.curriculum['modules']:
            if topic is None or topic.lower() in module['title'].lower():
                resources.update(module['resources'])
        
        return list(resources)
