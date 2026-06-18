#!/usr/bin/env python3
"""
Reconnaissance Engine Module
Educational subdomain enumeration, technology detection, and endpoint discovery
"""

import socket
import requests
import re
from typing import Dict, List, Optional, Set
from datetime import datetime
import json
import os

class ReconEngine:
    """
    Educational reconnaissance engine for learning bug bounty methodologies
    Note: This uses safe, passive techniques only
    """
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'BugHunterPro-Educational/1.0'
        })
        self.timeout = 10
        self.results = {}
        
    def check_dns_records(self, domain: str) -> Dict[str, any]:
        """
        Check basic DNS records (educational demonstration)
        Note: For production use, integrate with dnspython library
        """
        results = {
            'domain': domain,
            'dns_records': {},
            'timestamp': datetime.now().isoformat()
        }
        
        record_types = ['A', 'AAAA', 'MX', 'NS', 'TXT']
        
        print(f"\n[*] Checking DNS records for {domain}...")
        
        # Basic socket lookup for A records (educational)
        try:
            ip = socket.gethostbyname(domain)
            results['dns_records']['A'] = [ip]
            print(f"  ✓ A Record: {ip}")
        except socket.gaierror:
            print(f"  ✗ No A record found")
        
        # Note: Full DNS enumeration requires dnspython library
        print("  ℹ For complete DNS enumeration, install dnspython: pip install dnspython")
        
        return results
    
    def detect_technologies(self, url: str) -> Dict[str, any]:
        """
        Detect web technologies using fingerprinting techniques
        Educational implementation based on headers and patterns
        """
        results = {
            'url': url,
            'technologies': [],
            'headers': {},
            'timestamp': datetime.now().isoformat()
        }
        
        print(f"\n[*] Detecting technologies for {url}...")
        
        try:
            response = self.session.get(url, timeout=self.timeout, allow_redirects=True)
            headers = response.headers
            
            results['headers'] = dict(headers)
            
            # Technology detection patterns
            tech_patterns = {
                'WordPress': r'wp-content|wordpress',
                'Joomla': r'joomla|com_content',
                'Drupal': r'drupal|sites/default',
                'Shopify': r'shopify|cdn.shopify',
                'Magento': r'magento|Mage',
                'Nginx': r'nginx',
                'Apache': r'apache',
                'Cloudflare': r'cloudflare',
                'AWS': r'x-amz|amazonaws',
                'jQuery': r'jquery',
                'React': r'react',
                'Angular': r'angular',
                'Vue.js': r'vue',
                'PHP': r'php|X-Powered-By.*PHP',
                'Node.js': r'node|express',
                'Python': r'python|django|flask',
                'Ruby': r'ruby|rails',
            }
            
            # Check headers
            content = response.text.lower()
            header_str = str(headers).lower()
            combined = content + header_str
            
            detected = []
            for tech, pattern in tech_patterns.items():
                if re.search(pattern, combined, re.IGNORECASE):
                    detected.append(tech)
                    print(f"  ✓ Detected: {tech}")
            
            results['technologies'] = detected
            
            # Security headers analysis
            security_headers = [
                'Strict-Transport-Security',
                'Content-Security-Policy',
                'X-Frame-Options',
                'X-Content-Type-Options',
                'X-XSS-Protection',
                'Referrer-Policy'
            ]
            
            missing_headers = []
            for header in security_headers:
                if header not in headers:
                    missing_headers.append(header)
            
            if missing_headers:
                print(f"  ⚠ Missing security headers: {', '.join(missing_headers)}")
                results['missing_security_headers'] = missing_headers
            
        except requests.RequestException as e:
            print(f"  ✗ Error: {e}")
            results['error'] = str(e)
        
        return results
    
    def find_endpoints(self, url: str) -> Dict[str, any]:
        """
        Discover endpoints using common patterns (educational)
        """
        results = {
            'url': url,
            'endpoints': [],
            'timestamp': datetime.now().isoformat()
        }
        
        print(f"\n[*] Discovering endpoints for {url}...")
        
        # Common endpoint patterns (educational list)
        common_paths = [
            '/api', '/api/v1', '/api/v2',
            '/admin', '/login', '/register',
            '/dashboard', '/profile', '/settings',
            '/robots.txt', '/sitemap.xml',
            '/.well-known/security.txt',
            '/graphql', '/graphiql',
            '/swagger', '/swagger.json', '/openapi.json',
            '/health', '/status', '/ping'
        ]
        
        found_endpoints = []
        
        for path in common_paths:
            test_url = url.rstrip('/') + path
            try:
                response = self.session.get(test_url, timeout=5, allow_redirects=False)
                if response.status_code < 400:
                    found_endpoints.append({
                        'url': test_url,
                        'status': response.status_code,
                        'length': len(response.content)
                    })
                    print(f"  ✓ [{response.status_code}] {path}")
            except:
                continue
        
        results['endpoints'] = found_endpoints
        print(f"\n[*] Found {len(found_endpoints)} endpoints")
        
        return results
    
    def extract_parameters(self, url: str) -> Dict[str, any]:
        """
        Extract URL parameters from discovered endpoints (educational)
        """
        results = {
            'url': url,
            'parameters': [],
            'timestamp': datetime.now().isoformat()
        }
        
        print(f"\n[*] Extracting parameters from {url}...")
        
        try:
            response = self.session.get(url, timeout=self.timeout)
            content = response.text
            
            # Find URL parameters in links (educational regex)
            param_pattern = r'[?&]([a-zA-Z_][a-zA-Z0-9_]*)='
            params = set(re.findall(param_pattern, content))
            
            # Find form parameters
            form_pattern = r'name=["\']([^"\']+)["\']'
            form_params = set(re.findall(form_pattern, content))
            
            all_params = params.union(form_params)
            
            for param in sorted(all_params):
                print(f"  • {param}")
                results['parameters'].append(param)
            
            print(f"\n[*] Found {len(all_params)} unique parameters")
            
        except Exception as e:
            print(f"  ✗ Error: {e}")
            results['error'] = str(e)
        
        return results
    
    def subdomain_enumeration(self, domain: str) -> Dict[str, any]:
        """
        Educational subdomain enumeration using common patterns
        Note: Real subdomain enumeration requires integration with services like
        Certificate Transparency logs, DNS databases, or tools like Amass/Subfinder
        """
        results = {
            'domain': domain,
            'subdomains': [],
            'timestamp': datetime.now().isoformat()
        }
        
        print(f"\n[*] Enumerating subdomains for {domain} (educational mode)...")
        
        # Common subdomain prefixes (educational list)
        common_subdomains = [
            'www', 'mail', 'ftp', 'admin', 'test', 'dev', 'staging',
            'api', 'app', 'mobile', 'm', 'blog', 'shop', 'store',
            'support', 'help', 'docs', 'status', 'cdn', 'assets'
        ]
        
        found = []
        for sub in common_subdomains:
            candidate = f"{sub}.{domain}"
            try:
                socket.gethostbyname(candidate)
                found.append(candidate)
                print(f"  ✓ {candidate}")
            except socket.gaierror:
                continue
        
        results['subdomains'] = found
        print(f"\n[*] Found {len(found)} subdomains (limited educational scan)")
        print("  ℹ For comprehensive subdomain enumeration, use dedicated tools:")
        print("     - Amass: https://github.com/owasp-amass/amass")
        print("     - Subfinder: https://github.com/projectdiscovery/subfinder")
        print("     - Findomain: https://github.com/findomain/findomain")
        
        return results
    
    def run_full_recon(self, target: str) -> Dict[str, any]:
        """Run complete reconnaissance suite"""
        print("\n" + "="*60)
        print("RUNNING FULL RECONNAISSANCE")
        print("="*60)
        
        results = {
            'target': target,
            'scan_date': datetime.now().isoformat(),
            'modules': {}
        }
        
        # DNS Check
        results['modules']['dns'] = self.check_dns_records(target)
        
        # If it's a URL, run web-based recon
        if target.startswith('http'):
            results['modules']['technologies'] = self.detect_technologies(target)
            results['modules']['endpoints'] = self.find_endpoints(target)
            results['modules']['parameters'] = self.extract_parameters(target)
        else:
            # Try as domain
            results['modules']['subdomains'] = self.subdomain_enumeration(target)
            url = f"https://{target}"
            results['modules']['technologies'] = self.detect_technologies(url)
        
        return results
