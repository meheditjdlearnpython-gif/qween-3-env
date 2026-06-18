"""
BugHunter Pro - Core Package Initialization
Educational Bug Bounty Learning & Reconnaissance Platform
"""

from .main_menu import main
from .recon_engine import ReconEngine
from .vuln_scanner import VulnerabilityScanner
from .learning_hub import LearningHub
from .ai_assistant import AIAssistant
from .safety_gate import SafetyGate

__all__ = [
    'main',
    'ReconEngine', 
    'VulnerabilityScanner',
    'LearningHub',
    'AIAssistant',
    'SafetyGate'
]

__version__ = "1.0.0"
__author__ = "Educational Security Research"
__license__ = "MIT"
