#!/usr/bin/env python3
"""
Complexity Heatmap v0.1 - Dead Simple MVP
Counts lines per file and prints a color-coded heatmap.
"""
import sys
from pathlib import Path

# ANSI color codes for heatmap
COLORS = {
    'green': '\033[92m',
    'yellow': '\033[93m',
    'orange': '\033[38;5;208m',
    'red': '\033[91m',
    'reset': '\033[0m'
}

def get_color(line_count):
    """Map line count to color (simple thresholds)"""
    if line_count < 50:
        return COLORS['green']
    elif line_count < 150:
        return COLORS['yellow']
    elif line_count < 300:
        return COLORS['orange']
    else:
        return COLORS['red']

def analyze_file(filepath):
    """Count lines in a file (ignore empty and comments)"""
    try:
        lines = filepath.read_text().splitlines()
        # Count non-empty lines (basic filtering)
        code_lines = [l for l in lines if l.strip() and not l.strip().startswith('#')]
        return len(code_lines)
    except:
        return 0

def main():
    target = Path(sys.argv[1] if len(sys.argv) > 1 else '.')
    
    # Supported extensions
    extensions = {'.py', '.js', '.ts', '.go', '.rs', '.java', '.cpp', '.c'}
    
    # Find all code files
    files = []
    for ext in extensions:
        files.extend(target.rglob(f'*{ext}'))
    
    if not files:
        print("No code files found!")
        return
    
    # Analyze and sort by line count
    results = [(f, analyze_file(f)) for f in files]
    results.sort(key=lambda x: x[1], reverse=True)
    
    # Print heatmap
    print(f"\n🔥 Complexity Heatmap for {target}\n")
    print(f"{'Lines':>6}  {'File'}")
    print(f"{'-'*6}  {'-'*50}")
    
    for filepath, line_count in results:
        color = get_color(line_count)
        rel_path = filepath.relative_to(target)
        print(f"{color}{line_count:6d}{COLORS['reset']}  {rel_path}")
    
    # Summary stats
    total_lines = sum(lc for _, lc in results)
    avg_lines = total_lines // len(results) if results else 0
    print(f"\n📊 Total: {len(results)} files, {total_lines} lines, avg {avg_lines} lines/file")

if __name__ == '__main__':
    main()
