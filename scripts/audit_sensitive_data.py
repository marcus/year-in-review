#!/usr/bin/env python3
"""
Audit script to detect potential real/sensitive data in the codebase.
Run this before committing to ensure no real conversation data is being committed.
"""

import os
import json
import re
import sys
from pathlib import Path

# Patterns that might indicate real data
SUSPICIOUS_PATTERNS = {
    'real_names': re.compile(r'\b(Marcus|Joe|Alice|Bob|Charlie|Bonnie)\b', re.IGNORECASE),
    'phone_numbers': re.compile(r'\+?1?\s?(?:\(\d{3}\)|\d{3})[-.\s]?\d{3}[-.\s]?\d{4}'),
    'email_addresses': re.compile(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'),
    'chat_ids': re.compile(r"chat_id['\"]?\s*[:=]\s*['\"]?(\d+)['\"]?"),
    'real_conversations': re.compile(r'(message|text)[\'"]?\s*:\s*[\'"][^\'\"]{50,}[\'"]'),
}

# Generic/example names that are safe to have in the codebase
SAFE_GENERIC_NAMES = ['jane', 'john']
SAFE_CHAT_IDS = ['123', '756'] 

# Files/directories to check
CHECK_PATHS = [
    'stats.example.json',
    'images.example.json',
    'src/data/config.json',
    'src/components/',
    'scripts/',
]

# Files to skip
SKIP_PATHS = [
    'node_modules/',
    '.git/',
    'dist/',
    'build/',
    '__pycache__/',
]

def should_skip(path):
    """Check if path should be skipped."""
    for skip in SKIP_PATHS:
        if skip in str(path):
            return True
    return False

def check_file(filepath):
    """Check a single file for suspicious patterns."""
    issues = []

    if not os.path.exists(filepath):
        return issues

    try:
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
            lines = content.split('\n')
    except Exception as e:
        return [f"Error reading {filepath}: {e}"]

    # Check for suspicious patterns
    for pattern_name, pattern in SUSPICIOUS_PATTERNS.items():
        for line_num, line in enumerate(lines, 1):
            matches = pattern.findall(line)
            if matches and 'example' not in line.lower():
                # For real_names pattern, skip if it's only safe generic names
                if pattern_name == 'real_names':
                    if 'audit_sensitive_data.py' in filepath:
                        continue
                    line_lower = line.lower()
                    has_unsafe_names = any(
                        name in line_lower
                        for name in ['marcus', 'joe', 'alice', 'bob', 'charlie', 'bonnie']
                        if name not in SAFE_GENERIC_NAMES
                    )
                    if not has_unsafe_names:
                        continue
                
                # Skip placeholder conversations
                if pattern_name == 'real_conversations' and 'placeholder' in line.lower():
                    continue
                
                # Skip safe example phone numbers
                if pattern_name == 'phone_numbers' and ('555010' in line or '555-010' in line or '555.010' in line):
                    continue
                
                # Skip safe chat IDs
                if pattern_name == 'chat_ids':
                    line_lower = line.lower()
                    is_safe_chat_id = any(f'"{cid}"' in line_lower or f': {cid}' in line_lower for cid in SAFE_CHAT_IDS)
                    if is_safe_chat_id:
                        continue

                issues.append({
                    'file': filepath,
                    'line': line_num,
                    'pattern': pattern_name,
                    'content': line[:100].strip()
                })

    return issues

def check_stats_json():
    """Specifically check stats.json for real conversation data."""
    issues = []
    stats_path = 'src/data/stats.json'

    if not os.path.exists(stats_path):
        return issues

    try:
        with open(stats_path, 'r') as f:
            data = json.load(f)
    except Exception as e:
        return [f"Error reading stats.json: {e}"]

    # Check for real conversation text
    def check_text(obj, path=''):
        problems = []
        if isinstance(obj, dict):
            for key, value in obj.items():
                new_path = f"{path}.{key}" if path else key
                if key in ['text', 'message', 'content'] and isinstance(value, str):
                    # Check if text looks too real/long (not generic)
                    if len(value) > 100 or value.count(' ') > 15:
                        # Check if it's not an example
                        if 'example' not in value.lower() and 'test' not in value.lower():
                            problems.append({
                                'field': new_path,
                                'content': value[:100] + '...',
                                'length': len(value)
                            })
                problems.extend(check_text(value, new_path))
        elif isinstance(obj, list):
            for item in obj:
                problems.extend(check_text(item, path))
        return problems

    text_issues = check_text(data)
    if text_issues:
        issues.append({
            'file': stats_path,
            'type': 'potential_real_conversation_data',
            'details': text_issues
        })

    return issues

def main():
    """Run all audits."""
    print("🔍 Auditing for sensitive/real data...\n")

    all_issues = []

    # Check specified paths
    for check_path in CHECK_PATHS:
        if os.path.isfile(check_path):
            issues = check_file(check_path)
            all_issues.extend(issues)
        elif os.path.isdir(check_path):
            for filepath in Path(check_path).rglob('*'):
                if filepath.is_file() and not should_skip(str(filepath)):
                    issues = check_file(str(filepath))
                    all_issues.extend(issues)

    # Check stats.json specifically
    json_issues = check_stats_json()
    all_issues.extend(json_issues)

    # Report findings
    if all_issues:
        print("⚠️  FOUND POTENTIAL SENSITIVE DATA:\n")
        for issue in all_issues:
            if isinstance(issue, dict):
                if 'line' in issue:
                    print(f"  📄 {issue['file']}:{issue['line']}")
                    print(f"     Pattern: {issue['pattern']}")
                    print(f"     Content: {issue['content']}")
                elif 'type' in issue:
                    print(f"  📄 {issue['file']}")
                    print(f"     Type: {issue['type']}")
                    for detail in issue['details']:
                        print(f"     - {detail}")
                else:
                    print(f"  {issue}")
            else:
                print(f"  {issue}")
        print(f"\n❌ Found {len(all_issues)} potential issues")
        print("\n💡 Tips:")
        print("  - Use generic/anonymized data for stats.json")
        print("  - Don't commit real config.yaml with real names")
        print("  - Never commit messages.db or extracted real data")
        print("  - Use config.local.yaml for real configuration")
        return 1
    else:
        print("✅ No sensitive data detected!")
        print("✅ Safe to commit")
        return 0

if __name__ == '__main__':
    sys.exit(main())
