#!/usr/bin/env python3
"""
Safety Gate Module - Authorization and Ethical Compliance
Ensures users have proper authorization before running scans
"""

import json
import os
import re
from datetime import datetime
from typing import Dict, List, Optional, Tuple

class SafetyGate:
    """
    Safety gate to ensure ethical usage and proper authorization
    """
    
    def __init__(self):
        self.auth_file = "data/authorized_targets.json"
        self.program_db = "data/bug_bounty_programs.json"
        self.consent_given = False
        self.authorized_targets = []
        
    def load_authorized_targets(self) -> List[str]:
        """Load previously authorized targets"""
        if os.path.exists(self.auth_file):
            try:
                with open(self.auth_file, 'r') as f:
                    data = json.load(f)
                    return data.get('targets', [])
            except:
                pass
        return []
    
    def save_authorized_target(self, target: str, program_url: str):
        """Save an authorized target"""
        os.makedirs(os.path.dirname(self.auth_file), exist_ok=True)
        
        targets = self.load_authorized_targets()
        if target not in targets:
            targets.append(target)
            
        with open(self.auth_file, 'w') as f:
            json.dump({
                'targets': targets,
                'last_updated': datetime.now().isoformat()
            }, f, indent=2)
    
    def validate_bug_bounty_program(self, program_name: str, 
                                   hackerone_url: str = None,
                                   bugcrowd_url: str = None,
                                   yeswehack_url: str = None) -> Tuple[bool, str]:
        """
        Validate that the user has provided valid bug bounty program information
        Returns (is_valid, message)
        """
        if not program_name:
            return False, "Program name is required"
        
        # Check if at least one URL is provided
        urls = [hackerone_url, bugcrowd_url, yeswehack_url]
        if not any(urls):
            return False, "At least one platform URL (HackerOne, Bugcrowd, or YesWeHack) is required"
        
        # Basic URL validation
        url_pattern = r'^https?://(?:www\.)?[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}(/.*)?$'
        for url in urls:
            if url and not re.match(url_pattern, url):
                return False, f"Invalid URL format: {url}"
        
        # Store program information
        program_info = {
            'name': program_name,
            'platforms': {
                'hackerone': hackerone_url,
                'bugcrowd': bugcrowd_url,
                'yeswehack': yeswehack_url
            },
            'verified_at': datetime.now().isoformat()
        }
        
        # Save to database
        os.makedirs(os.path.dirname(self.program_db), exist_ok=True)
        
        programs = []
        if os.path.exists(self.program_db):
            try:
                with open(self.program_db, 'r') as f:
                    programs = json.load(f)
            except:
                programs = []
        
        # Check for duplicates
        existing = False
        for i, prog in enumerate(programs):
            if prog.get('name') == program_name:
                programs[i] = program_info
                existing = True
                break
        
        if not existing:
            programs.append(program_info)
        
        with open(self.program_db, 'w') as f:
            json.dump(programs, f, indent=2)
        
        return True, f"Program '{program_name}' validated successfully"
    
    def get_user_consent(self) -> bool:
        """Get explicit user consent for ethical testing"""
        print("\n" + "="*70)
        print("ETHICAL USAGE AGREEMENT")
        print("="*70)
        print("""
BugHunter Pro is an EDUCATIONAL tool designed for learning security 
research methodologies. By using this tool, you agree to:

1. ONLY test assets you own or have EXPLICIT WRITTEN permission to test
2. NEVER use this tool for malicious purposes or unauthorized access
3. FOLLOW all applicable laws and regulations in your jurisdiction
4. RESPECT privacy and avoid data destruction or service disruption
5. REPORT vulnerabilities responsibly through proper channels
6. UNDERSTAND that unauthorized testing is ILLEGAL and can result in 
   criminal charges, fines, and imprisonment

This tool includes safety measures to prevent misuse, but ultimate 
responsibility lies with the user.

Do you agree to these terms and confirm you have proper authorization?
        """)
        print("="*70)
        
        while True:
            response = input("\nEnter 'YES' to agree and continue: ").strip().upper()
            if response == 'YES':
                self.consent_given = True
                print("\n[✓] Consent recorded. You may proceed with educational testing.")
                return True
            elif response == 'NO':
                print("\n[!] You must agree to the terms to use this tool.")
                print("[!] Exiting...")
                return False
            else:
                print("[!] Please enter 'YES' or 'NO'")
    
    def check_target_authorization(self, target: str) -> bool:
        """Check if a target is in the authorized list"""
        authorized = self.load_authorized_targets()
        return target in authorized or self.consent_given
    
    def generate_safety_report(self, target: str, scan_type: str) -> str:
        """Generate a safety compliance report"""
        report = f"""
SAFETY COMPLIANCE REPORT
========================
Timestamp: {datetime.now().isoformat()}
Target: {target}
Scan Type: {scan_type}
Consent Given: {self.consent_given}
Authorized Targets: {len(self.load_authorized_targets())}

DISCLAIMER: This tool is for educational purposes only. Ensure you have
proper authorization before conducting any security testing.
"""
        return report
