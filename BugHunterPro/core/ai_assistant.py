#!/usr/bin/env python3
"""
AI Assistant Module - Local LLM Integration for Bug Bounty Analysis
Uses lightweight local models for vulnerability analysis and report generation
"""

import json
import os
from typing import Dict, List, Optional
from datetime import datetime

class AIAssistant:
    """
    AI assistant for bug bounty analysis using local models
    Supports integration with Ollama (Llama 3.2, Qwen) or other local LLMs
    """
    
    def __init__(self):
        self.model_name = "llama3.2:1b"  # Default lightweight model
        self.api_endpoint = "http://localhost:11434"  # Ollama default
        self.knowledge_base = self._load_knowledge_base()
        
    def _load_knowledge_base(self) -> Dict:
        """Load vulnerability knowledge base for AI assistance"""
        return {
            'vulnerabilities': {
                'SQL Injection': {
                    'severity': 'HIGH',
                    'cvss_range': '6.5-9.8',
                    'description': 'SQL injection allows attackers to interfere with database queries',
                    'indicators': [
                        'Database error messages in response',
                        'Unexpected data returned',
                        'Time delays with time-based payloads',
                        'Boolean-based true/false responses'
                    ],
                    'remediation': [
                        'Use parameterized queries/prepared statements',
                        'Implement input validation',
                        'Apply least privilege to database accounts',
                        'Use stored procedures'
                    ],
                    'tools': ['sqlmap', 'Burp Suite', 'Havij'],
                    'references': [
                        'https://owasp.org/www-community/attacks/SQL_Injection',
                        'https://portswigger.net/web-security/sql-injection'
                    ]
                },
                'XSS': {
                    'severity': 'MEDIUM-HIGH',
                    'cvss_range': '4.0-8.0',
                    'description': 'Cross-Site Scripting allows execution of malicious scripts',
                    'indicators': [
                        'Script tags reflected in response',
                        'Event handlers executed',
                        'JavaScript context injection',
                        'DOM manipulation possible'
                    ],
                    'remediation': [
                        'Output encoding based on context',
                        'Content Security Policy (CSP) headers',
                        'Input validation and sanitization',
                        'HTTPOnly and Secure flags on cookies'
                    ],
                    'tools': ['XSStrike', 'Burp Suite', 'BeEF'],
                    'references': [
                        'https://owasp.org/www-community/attacks/xss/',
                        'https://portswigger.net/web-security/cross-site-scripting'
                    ]
                },
                'SSRF': {
                    'severity': 'HIGH',
                    'cvss_range': '6.5-9.0',
                    'description': 'Server-Side Request Forgery forces server to make unintended requests',
                    'indicators': [
                        'Internal IP addresses in responses',
                        'Access to cloud metadata endpoints',
                        'Unexpected network behavior',
                        'Time delays with internal resources'
                    ],
                    'remediation': [
                        'Validate and whitelist allowed URLs',
                        'Disable unnecessary URL schemes',
                        'Network segmentation',
                        'Use allowlists for domains/IPs'
                    ],
                    'tools': ['Burp Suite', 'SSRFmap', 'Custom scripts'],
                    'references': [
                        'https://owasp.org/www-community/attacks/Server_Side_Request_Forgery',
                        'https://portswigger.net/web-security/ssrf'
                    ]
                },
                'Directory Traversal': {
                    'severity': 'MEDIUM-HIGH',
                    'cvss_range': '5.0-8.5',
                    'description': 'Access files outside the intended directory',
                    'indicators': [
                        'Contents of /etc/passwd or win.ini',
                        'Source code disclosure',
                        'Configuration file exposure',
                        'Path manipulation successful'
                    ],
                    'remediation': [
                        'Input validation and sanitization',
                        'Use chroot jails or containers',
                        'Proper file permissions',
                        'Avoid passing user input to file APIs'
                    ],
                    'tools': ['Burp Suite', 'ffuf', 'dirb'],
                    'references': [
                        'https://owasp.org/www-community/attacks/Path_Traversal',
                        'https://portswigger.net/web-security/file-path-traversal'
                    ]
                },
                'IDOR': {
                    'severity': 'MEDIUM-HIGH',
                    'cvss_range': '4.0-8.0',
                    'description': 'Insecure Direct Object Reference allows unauthorized access',
                    'indicators': [
                        'Sequential IDs accessible',
                        'Access to other users data',
                        'Missing authorization checks',
                        'Predictable resource identifiers'
                    ],
                    'remediation': [
                        'Implement proper authorization checks',
                        'Use unpredictable IDs (UUIDs)',
                        'Session-based access control',
                        'Indirect reference maps'
                    ],
                    'tools': ['Burp Suite', 'Autorize', 'Manual testing'],
                    'references': [
                        'https://owasp.org/www-project-web-security-testing-guide/latest/4-Web_Application_Security_Testing/05-Authorization_Testing/04-Testing_for_Insecure_Direct_Object_References',
                        'https://portswigger.net/web-security/access-control/idor'
                    ]
                }
            },
            'report_templates': {
                'critical': {
                    'structure': [
                        'Title: Clear and specific vulnerability name',
                        'Summary: Brief overview of the issue',
                        'Impact: Business and technical impact',
                        'Steps to Reproduce: Detailed, numbered steps',
                        'Proof of Concept: Code/screenshots',
                        'Remediation: Specific fix recommendations',
                        'References: Relevant links and CVEs'
                    ],
                    'response_time': '24-48 hours',
                    'bounty_range': '$1000-$10000+'
                },
                'high': {
                    'structure': [
                        'Title: Specific vulnerability name',
                        'Summary: Concise description',
                        'Impact: What can an attacker achieve',
                        'Steps to Reproduce: Clear reproduction steps',
                        'Evidence: Screenshots or logs',
                        'Recommendation: Fix suggestions'
                    ],
                    'response_time': '2-5 days',
                    'bounty_range': '$500-$3000'
                },
                'medium': {
                    'structure': [
                        'Title: Vulnerability type',
                        'Description: What was found',
                        'Impact: Limited scope impact',
                        'Reproduction: Steps to reproduce',
                        'Mitigation: How to fix'
                    ],
                    'response_time': '1-2 weeks',
                    'bounty_range': '$100-$1000'
                },
                'low': {
                    'structure': [
                        'Title: Issue name',
                        'Description: Brief explanation',
                        'Impact: Minimal impact',
                        'Recommendation: Suggestion'
                    ],
                    'response_time': '2-4 weeks',
                    'bounty_range': '$0-$500'
                }
            }
        }
    
    def analyze_vulnerability(self, vuln_type: str, evidence: str) -> Dict:
        """
        Analyze a potential vulnerability using knowledge base
        In production, this would call a local LLM via Ollama API
        """
        vuln_info = self.knowledge_base['vulnerabilities'].get(vuln_type)
        
        if not vuln_info:
            return {
                'status': 'unknown',
                'message': f'Vulnerability type "{vuln_type}" not in knowledge base',
                'recommendation': 'Manual review required'
            }
        
        analysis = {
            'vulnerability': vuln_type,
            'severity': vuln_info['severity'],
            'cvss_range': vuln_info['cvss_range'],
            'description': vuln_info['description'],
            'evidence_analysis': self._analyze_evidence(evidence, vuln_type),
            'indicators_to_check': vuln_info['indicators'],
            'remediation_steps': vuln_info['remediation'],
            'recommended_tools': vuln_info['tools'],
            'references': vuln_info['references'],
            'confidence': 'MEDIUM',  # Would be calculated by LLM in production
            'timestamp': datetime.now().isoformat()
        }
        
        return analysis
    
    def _analyze_evidence(self, evidence: str, vuln_type: str) -> Dict:
        """
        Analyze provided evidence for vulnerability indicators
        Simplified version - would use LLM in production
        """
        indicators_found = []
        
        # Simple pattern matching (would be LLM-based in production)
        if vuln_type == 'SQL Injection':
            sql_patterns = ['SQL', 'mysql', 'ORA-', 'PostgreSQL', 'syntax error']
            for pattern in sql_patterns:
                if pattern.lower() in evidence.lower():
                    indicators_found.append(f'SQL-related pattern: {pattern}')
        
        elif vuln_type == 'XSS':
            xss_patterns = ['<script', 'alert(', 'onerror', 'javascript:', '<img']
            for pattern in xss_patterns:
                if pattern.lower() in evidence.lower():
                    indicators_found.append(f'XSS pattern: {pattern}')
        
        elif vuln_type == 'SSRF':
            ssrf_patterns = ['localhost', '127.0.0.1', '169.254', 'internal']
            for pattern in ssrf_patterns:
                if pattern.lower() in evidence.lower():
                    indicators_found.append(f'SSRF indicator: {pattern}')
        
        elif vuln_type == 'Directory Traversal':
            traversal_patterns = ['../', '..\\', '/etc/passwd', 'win.ini']
            for pattern in traversal_patterns:
                if pattern in evidence:
                    indicators_found.append(f'Traversal pattern: {pattern}')
        
        elif vuln_type == 'IDOR':
            idor_patterns = ['id=', 'user_id=', 'account=', 'uid=']
            for pattern in idor_patterns:
                if pattern.lower() in evidence.lower():
                    indicators_found.append(f'IDOR indicator: {pattern}')
        
        return {
            'evidence_length': len(evidence),
            'indicators_found': indicators_found,
            'strength': 'STRONG' if len(indicators_found) > 2 else 'WEAK' if len(indicators_found) > 0 else 'NONE'
        }
    
    def generate_report(self, findings: List[Dict], target: str) -> str:
        """Generate a professional bug bounty report"""
        report = []
        report.append("=" * 70)
        report.append("BUG BOUNTY VULNERABILITY REPORT")
        report.append("=" * 70)
        report.append(f"\nTarget: {target}")
        report.append(f"Report Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append(f"Total Findings: {len(findings)}")
        report.append("\n" + "=" * 70)
        
        # Group by severity
        by_severity = {'CRITICAL': [], 'HIGH': [], 'MEDIUM': [], 'LOW': [], 'INFO': []}
        for finding in findings:
            severity = finding.get('severity', 'INFO').upper()
            if severity in by_severity:
                by_severity[severity].append(finding)
            else:
                by_severity['INFO'].append(finding)
        
        for severity in ['CRITICAL', 'HIGH', 'MEDIUM', 'LOW', 'INFO']:
            if by_severity[severity]:
                report.append(f"\n{severity} SEVERITY FINDINGS ({len(by_severity[severity])})")
                report.append("-" * 70)
                
                for i, finding in enumerate(by_severity[severity], 1):
                    report.append(f"\n[{severity}-{i}] {finding.get('type', 'Unknown')}")
                    report.append(f"URL/Location: {finding.get('url', 'N/A')}")
                    report.append(f"Description: {finding.get('description', 'No description')}")
                    
                    if 'recommendation' in finding:
                        report.append(f"Recommendation: {finding['recommendation']}")
                    
                    if 'evidence' in finding:
                        report.append(f"Evidence: {finding['evidence'][:200]}...")
        
        report.append("\n" + "=" * 70)
        report.append("END OF REPORT")
        report.append("=" * 70)
        
        return "\n".join(report)
    
    def get_remediation_advice(self, vuln_type: str) -> List[str]:
        """Get remediation advice for a vulnerability type"""
        vuln_info = self.knowledge_base['vulnerabilities'].get(vuln_type)
        if vuln_info:
            return vuln_info.get('remediation', [])
        return ['Manual review required - no automated advice available']
    
    def suggest_tools(self, vuln_type: str) -> List[str]:
        """Suggest tools for testing a specific vulnerability"""
        vuln_info = self.knowledge_base['vulnerabilities'].get(vuln_type)
        if vuln_info:
            return vuln_info.get('tools', [])
        return ['Burp Suite', 'Manual testing']
    
    def get_report_template(self, severity: str) -> Dict:
        """Get report template based on severity"""
        templates = self.knowledge_base.get('report_templates', {})
        severity_key = severity.lower()
        
        if severity_key in templates:
            return templates[severity_key]
        elif severity_key == 'critical':
            return templates['critical']
        else:
            return templates['medium']
    
    def query_local_llm(self, prompt: str, model: str = None) -> str:
        """
        Query a local LLM (Ollama) for analysis
        This is a placeholder - would require Ollama running locally
        """
        model = model or self.model_name
        
        # Check if Ollama is available
        try:
            import requests
            response = requests.post(
                f"{self.api_endpoint}/api/generate",
                json={
                    "model": model,
                    "prompt": prompt,
                    "stream": False
                },
                timeout=30
            )
            
            if response.status_code == 200:
                return response.json().get('response', 'No response from model')
            else:
                return f"LLM unavailable. Using rule-based analysis instead."
                
        except Exception as e:
            return f"LLM not available ({str(e)}). Using built-in knowledge base."
