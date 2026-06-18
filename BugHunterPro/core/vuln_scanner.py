#!/usr/bin/env python3
"""
Vulnerability Scanner Module - Educational Only
Safe, non-destructive vulnerability detection for learning purposes
"""

import requests
import re
from typing import Dict, List, Optional
from datetime import datetime
import html

class VulnerabilityScanner:
    """
    Educational vulnerability scanner for learning security testing
    IMPORTANT: This uses SAFE, non-destructive payloads only
    """
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'BugHunterPro-Educational/1.0'
        })
        self.timeout = 10
        
        # Safe educational payloads (non-destructive)
        self.xss_payloads = [
            '<script>alert("XSS-EDU")</script>',
            '<img src=x onerror=alert("XSS-EDU")>',
            '"><script>alert("XSS-EDU")</script>',
        ]
        
        self.sqli_payloads = [
            "' OR '1'='1",
            "1' OR '1'='1' --",
            "1; SELECT * FROM users --",
        ]
        
        self.traversal_payloads = [
            '../../../etc/passwd',
            '..\\..\\..\\windows\\win.ini',
            '....//....//....//etc/passwd',
        ]
    
    def test_sql_injection(self, url: str, params: List[str] = None) -> Dict[str, any]:
        """
        Test for SQL injection vulnerabilities (educational, safe payloads)
        """
        results = {
            'type': 'SQL Injection Test',
            'url': url,
            'findings': [],
            'timestamp': datetime.now().isoformat(),
            'safe_mode': True
        }
        
        print(f"\n[*] Testing for SQL Injection (educational mode)...")
        
        try:
            # Test with URL parameters if provided
            test_urls = [url]
            
            if params:
                for param in params:
                    for payload in self.sqli_payloads[:2]:  # Limit payloads for safety
                        test_url = f"{url}?{param}={payload}"
                        test_urls.append(test_url)
            
            for test_url in test_urls:
                try:
                    response = self.session.get(test_url, timeout=self.timeout)
                    
                    # Check for SQL error patterns (educational indicators)
                    sql_errors = [
                        r'SQL syntax',
                        r'MySQL.*error',
                        r'PostgreSQL.*error',
                        r'ORA-\d{5}',
                        r'SQLite.*error',
                        r'unclosed quotation mark',
                        r'SQLServer.*error'
                    ]
                    
                    for error_pattern in sql_errors:
                        if re.search(error_pattern, response.text, re.IGNORECASE):
                            finding = {
                                'severity': 'HIGH',
                                'type': 'Potential SQL Injection',
                                'url': test_url,
                                'indicator': f'Error pattern detected: {error_pattern}',
                                'recommendation': 'Use parameterized queries, input validation'
                            }
                            results['findings'].append(finding)
                            print(f"  ⚠ Potential SQL injection indicator found")
                            break
                    
                except Exception as e:
                    continue
            
            if not results['findings']:
                print("  ✓ No obvious SQL injection indicators found")
                print("  ℹ Note: This is a basic educational test. Real SQLi detection requires advanced tools like sqlmap.")
            
        except Exception as e:
            results['error'] = str(e)
            print(f"  ✗ Error: {e}")
        
        return results
    
    def test_xss(self, url: str, params: List[str] = None) -> Dict[str, any]:
        """
        Test for XSS vulnerabilities (educational, safe payloads)
        """
        results = {
            'type': 'XSS Test',
            'url': url,
            'findings': [],
            'timestamp': datetime.now().isoformat(),
            'safe_mode': True
        }
        
        print(f"\n[*] Testing for XSS (educational mode)...")
        
        try:
            test_urls = [url]
            
            if params:
                for param in params:
                    for payload in self.xss_payloads[:2]:  # Limit for safety
                        test_url = f"{url}?{param}={payload}"
                        test_urls.append(test_url)
            
            for test_url in test_urls:
                try:
                    response = self.session.get(test_url, timeout=self.timeout)
                    
                    # Check if payload is reflected without proper encoding
                    for payload in self.xss_payloads[:2]:
                        if payload in response.text:
                            # Check if it's properly encoded
                            if '<script>' in response.text and '&lt;script&gt;' not in response.text:
                                finding = {
                                    'severity': 'HIGH',
                                    'type': 'Potential Reflected XSS',
                                    'url': test_url,
                                    'payload': payload,
                                    'recommendation': 'Implement proper output encoding, CSP headers'
                                }
                                results['findings'].append(finding)
                                print(f"  ⚠ Potential XSS: Payload reflected without encoding")
                                break
                    
                except Exception as e:
                    continue
            
            if not results['findings']:
                print("  ✓ No obvious XSS indicators found")
                print("  ℹ Note: Comprehensive XSS testing requires tools like XSStrike.")
            
        except Exception as e:
            results['error'] = str(e)
            print(f"  ✗ Error: {e}")
        
        return results
    
    def test_directory_traversal(self, url: str) -> Dict[str, any]:
        """
        Test for directory traversal vulnerabilities (educational)
        """
        results = {
            'type': 'Directory Traversal Test',
            'url': url,
            'findings': [],
            'timestamp': datetime.now().isoformat(),
            'safe_mode': True
        }
        
        print(f"\n[*] Testing for Directory Traversal (educational mode)...")
        
        try:
            for payload in self.traversal_payloads[:2]:
                test_url = f"{url}?file={payload}"
                try:
                    response = self.session.get(test_url, timeout=self.timeout)
                    
                    # Check for sensitive file content indicators
                    if 'root:' in response.text or '[extensions]' in response.text:
                        finding = {
                            'severity': 'HIGH',
                            'type': 'Potential Directory Traversal',
                            'url': test_url,
                            'indicator': 'Sensitive file content detected',
                            'recommendation': 'Validate and sanitize file paths, use chroot jails'
                        }
                        results['findings'].append(finding)
                        print(f"  ⚠ Potential directory traversal detected")
                        break
                    
                except Exception as e:
                    continue
            
            if not results['findings']:
                print("  ✓ No obvious directory traversal indicators found")
            
        except Exception as e:
            results['error'] = str(e)
            print(f"  ✗ Error: {e}")
        
        return results
    
    def check_security_headers(self, url: str) -> Dict[str, any]:
        """
        Check for missing security headers
        """
        results = {
            'type': 'Security Headers Check',
            'url': url,
            'findings': [],
            'headers_present': [],
            'headers_missing': [],
            'timestamp': datetime.now().isoformat()
        }
        
        print(f"\n[*] Checking security headers...")
        
        required_headers = {
            'Strict-Transport-Security': 'Prevents protocol downgrade attacks',
            'Content-Security-Policy': 'Prevents XSS and data injection attacks',
            'X-Frame-Options': 'Prevents clickjacking attacks',
            'X-Content-Type-Options': 'Prevents MIME type sniffing',
            'X-XSS-Protection': 'Enables browser XSS filtering',
            'Referrer-Policy': 'Controls referrer information',
            'Permissions-Policy': 'Controls browser features'
        }
        
        try:
            response = self.session.get(url, timeout=self.timeout)
            headers = response.headers
            
            for header, description in required_headers.items():
                if header in headers:
                    results['headers_present'].append(header)
                    print(f"  ✓ {header}")
                else:
                    results['headers_missing'].append({
                        'header': header,
                        'description': description,
                        'severity': 'LOW'
                    })
                    print(f"  ⚠ Missing: {header}")
            
            if results['headers_missing']:
                results['findings'] = [{
                    'severity': 'LOW',
                    'type': 'Missing Security Headers',
                    'missing_headers': [h['header'] for h in results['headers_missing']],
                    'recommendation': 'Implement all recommended security headers'
                }]
            
        except Exception as e:
            results['error'] = str(e)
            print(f"  ✗ Error: {e}")
        
        return results
    
    def run_full_scan(self, url: str, params: List[str] = None) -> Dict[str, any]:
        """Run complete vulnerability scan (educational)"""
        print("\n" + "="*60)
        print("RUNNING EDUCATIONAL VULNERABILITY SCAN")
        print("="*60)
        print("\n⚠ DISCLAIMER: This is an EDUCATIONAL tool using safe payloads only.")
        print("   For comprehensive testing, use professional tools like:")
        print("   - sqlmap, XSStrike, Nuclei, Burp Suite, OWASP ZAP")
        print("="*60)
        
        results = {
            'target': url,
            'scan_date': datetime.now().isoformat(),
            'modules': {},
            'summary': {
                'total_findings': 0,
                'high': 0,
                'medium': 0,
                'low': 0
            }
        }
        
        # Run all tests
        results['modules']['sql_injection'] = self.test_sql_injection(url, params)
        results['modules']['xss'] = self.test_xss(url, params)
        results['modules']['directory_traversal'] = self.test_directory_traversal(url)
        results['modules']['security_headers'] = self.check_security_headers(url)
        
        # Calculate summary
        for module_name, module_results in results['modules'].items():
            findings = module_results.get('findings', [])
            for finding in findings:
                severity = finding.get('severity', 'LOW').lower()
                results['summary']['total_findings'] += 1
                if severity in results['summary']:
                    results['summary'][severity] += 1
        
        print("\n" + "="*60)
        print("SCAN SUMMARY")
        print("="*60)
        print(f"Total Findings: {results['summary']['total_findings']}")
        print(f"  High: {results['summary']['high']}")
        print(f"  Medium: {results['summary']['medium']}")
        print(f"  Low: {results['summary']['low']}")
        print("="*60)
        
        return results
