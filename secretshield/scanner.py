import os
import re
from typing import List, Dict, Set

# Regex patterns designed to capture the secret in the first capture group.
# We use lookarounds and context to minimize false positives.
PATTERNS = [
    {
        "name": "AWS Access Key ID",
        "regex": re.compile(r'(AKIA[0-9A-Z]{16})'),
        "mask_chars": 4
    },
    {
        "name": "AWS Secret Access Key",
        "regex": re.compile(r'(?:AWS_SECRET_ACCESS_KEY|aws_secret_access_key)\s*[=:]\s*[\'\"]?([A-Za-z0-9/+=]{40})[\'\"]?'),
        "mask_chars": 4
    },
    {
        "name": "GitHub Personal Access Token",
        "regex": re.compile(r'(gh[ps]_[A-Za-z0-9_]{36,255})'),
        "mask_chars": 7
    },
    {
        "name": "Stripe Secret Key",
        "regex": re.compile(r'(sk_live_[0-9a-zA-Z]{24,})'),
        "mask_chars": 8
    },
    {
        # Matches variable assignments like API_KEY = "..." or PASSWORD='...'
        # Rejects empty strings, booleans, and integers to reduce noise.
        "name": "Generic Hardcoded Secret",
        "regex": re.compile(
            r'(?:^|\s)(?:API_KEY|API_SECRET|PASSWORD|SECRET|TOKEN|PRIVATE_KEY|AUTH_TOKEN)\s*[=:]\s*[\'\"]([^\'\"]{8,})[\'\"]',
            re.IGNORECASE
        ),
        "mask_chars": 4
    }
]

def mask_secret(secret: str, visible_chars: int = 4) -> str:
    """Masks a secret, leaving only the first few characters visible."""
    if len(secret) <= visible_chars:
        return '*' * len(secret)
    return secret[:visible_chars] + '*' * (len(secret) - visible_chars)

def scan_file(file_path: str) -> List[Dict[str, str]]:
    """Scans a single file for secrets. Handles binary and permission errors."""
    findings = []
    
    try:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            for line_num, line in enumerate(f, start=1):
                for pattern_info in PATTERNS:
                    match = pattern_info["regex"].search(line)
                    if match:
                        # Group 1 contains the actual secret
                        raw_secret = match.group(1)
                        masked = mask_secret(raw_secret, pattern_info["mask_chars"])
                        
                        findings.append({
                            "file": file_path,
                            "line": line_num,
                            "type": pattern_info["name"],
                            "secret_masked": masked
                        })
    except PermissionError:
        # Silently skip files we don't have permission to read
        pass
    except OSError:
        # Catch other OS-level errors (e.g., broken symlinks)
        pass
        
    return findings

def scan_directory(target_dir: str, exclude_dirs: Set[str]) -> List[Dict[str, str]]:
    """
    Recursively scans a directory. Prunes excluded directories during traversal
    for maximum performance.
    """
    all_findings = []
    
    for root, dirs, files in os.walk(target_dir, topdown=True):
        # Prune directories in-place so os.walk doesn't descend into them
        dirs[:] = [d for d in dirs if d not in exclude_dirs]
        
        for file in files:
            # Skip common non-text lock/files
            if file.endswith(('.lock', '.png', '.jpg', '.jpeg', '.gif', '.zip', '.tar', '.gz')):
                continue
                
            file_path = os.path.join(root, file)
            findings = scan_file(file_path)
            all_findings.extend(findings)
            
    return all_findings