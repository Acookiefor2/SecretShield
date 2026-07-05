import argparse
import sys
import os
from colorama import init, Fore, Style

from secretshield.scanner import scan_directory

# Initialize colorama for cross-platform colored output
init(autoreset=True)

DEFAULT_EXCLUDES = {'.git', 'node_modules', '__pycache__', '.venv', 'venv', '.env', 'dist', 'build'}

def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="secretshield",
        description="Scan a directory for accidentally hardcoded API keys, tokens, and secrets."
    )
    parser.add_argument(
        "target_dir",
        nargs="?",
        default=".",
        help="The directory to scan. Defaults to the current directory ('.')."
    )
    parser.add_argument(
        "--exclude",
        nargs="*",
        default=[],
        help="List of directory names to exclude from scanning (e.g., --exclude vendor cache). "
             f"Note: {', '.join(sorted(DEFAULT_EXCLUDES))} are excluded by default."
    )
    
    args = parser.parse_args(argv)
    
    target_path = os.path.abspath(args.target_dir)
    if not os.path.isdir(target_path):
        print(f"{Fore.RED}[ERROR]{Style.RESET_ALL} Directory not found: {target_path}")
        sys.exit(2)
        
    # Merge default excludes with user-provided excludes
    exclude_set = DEFAULT_EXCLUDES.union(set(args.exclude))
    
    print(f"{Fore.CYAN}[INFO]{Style.RESET_ALL} Scanning {target_path}...")
    print(f"{Fore.CYAN}[INFO]{Style.RESET_ALL} Excluding directories: {', '.join(sorted(exclude_set))}\n")
    
    findings = scan_directory(target_path, exclude_set)
    
    if not findings:
        print(f"{Fore.GREEN}[SUCCESS]{Style.RESET_ALL} No secrets found. You are safe to commit!")
        sys.exit(0)
        
    # Output results cleanly
    print(f"{Fore.RED}[ALERT]{Style.RESET_ALL} Found {len(findings)} potential secret(s):\n")
    
    # Group findings by file for cleaner output
    current_file = None
    for finding in findings:
        if finding["file"] != current_file:
            current_file = finding["file"]
            # Make the file path relative to the target directory for cleaner output
            rel_path = os.path.relpath(current_file, target_path)
            print(f"{Fore.WHITE}{Style.BRIGHT}File: {rel_path}{Style.RESET_ALL}")
            
        print(f"  {Fore.YELLOW}Line {finding['line']:<6}{Style.RESET_ALL} | "
              f"{finding['type']:<25} | "
              f"{Fore.RED}{finding['secret_masked']}{Style.RESET_ALL}")
              
    print(f"\n{Fore.RED}[WARNING]{Style.RESET_ALL} Do not commit these files without removing the secrets!")
    sys.exit(1)

if __name__ == "__main__":
    main()