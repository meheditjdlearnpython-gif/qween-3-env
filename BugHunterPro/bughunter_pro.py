#!/usr/bin/env python3
"""
BugHunter Pro - Educational Bug Bounty Learning & Reconnaissance Platform
Copyright (c) 2024 - Educational Purpose Only

This tool is designed for educational purposes to help security researchers
learn about bug bounty methodologies, reconnaissance techniques, and 
vulnerability scanning in a safe, ethical manner.

WARNING: Only use this tool on assets you own or have explicit written
permission to test. Unauthorized testing is illegal.
"""

import sys
import os

# Add the core module to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'core'))

from main_menu import main

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n[!] Interrupted by user. Exiting safely...")
        sys.exit(0)
    except Exception as e:
        print(f"\n[!] An error occurred: {e}")
        print("[!] Please report this issue on GitHub if it persists.")
        sys.exit(1)
