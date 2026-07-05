```markdown
# 🛡️ SecretShield

**SecretShield** is a lightweight, production-grade command-line tool designed for developers who want to catch accidentally hardcoded API keys, tokens, and passwords *before* they ever reach a Git repository.

It scans your local directory using context-aware regular expressions, masking the output so your secrets don't end up printed in plain text in your terminal logs.

## ✨ Features

- **Multi-Platform:** Works on Windows, macOS, and Linux.
- **Smart Detection:** Identifies AWS Keys, GitHub PATs, Stripe Keys, and generic variable assignments (e.g., `API_KEY = "..."`).
- **Secure Output:** Masks detected secrets (e.g., `AKIAIOSFODNN7*******`) to prevent accidental leaks via terminal history or CI logs.
- **Performance:** Prunes excluded directories at the filesystem walk level for blazing-fast scans.
- **CI/CD Ready:** Returns standard exit codes (`0` for clean, `1` for secrets found, `2` for errors) making it perfect for Git pre-commit hooks.

## 📦 Installation

### From Source (Recommended for development)

Clone the repository and install it in editable mode:

```bash
git clone https://github.com/acookiefor2/secretshield.git
cd secretshield
pip install -r requirements.txt
pip install -e .
```

### Via Pip (If published to PyPI)

```bash
pip install secretshield
```

## 🚀 Usage

Run the tool in your current directory:

```bash
secretshield
```

Run it against a specific directory:

```bash
secretshield /path/to/your/project
```

Exclude specific directories (Note: `.git`, `node_modules`, and `venv` are excluded by default):

```bash
secretshield /path/to/your/project --exclude vendor build logs
```

### Example Output

```text
[INFO] Scanning /Users/dev/my-project...
[INFO] Excluding directories: .git, __pycache__, node_modules, venv

[ALERT] Found 2 potential secret(s):

File: src/config.py
  Line 14     | AWS Access Key ID          | AKIA*******
  Line 15     | Generic Hardcoded Secret   | ****

[WARNING] Do not commit these files without removing the secrets!
```

## 🪝 Setup as a Git Pre-commit Hook

To ensure you never accidentally commit a secret, you can set up SecretShield as a Git hook. 

1. Navigate to your project's `.git/hooks` directory:
   ```bash
   cd /path/to/your/project/.git/hooks
   ```
2. Create a file named `pre-commit`:
   ```bash
   touch pre-commit
   ```
3. Open the file in your preferred editor and paste the following script:
   ```bash
   #!/bin/sh
   
   # Run SecretShield against the git repository root directory
   secretshield "$(git rev-parse --show-toplevel)"
   
   # SecretShield exits with code 1 if secrets are found.
   # This non-zero exit code halts the git commit process.
   ```
4. Make the script executable:
   ```bash
   chmod +x pre-commit
   ```

Now, every time you run `git commit`, SecretShield will scan your files. If it finds anything suspicious, the commit will be blocked!
