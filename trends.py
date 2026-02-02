#!/usr/bin/env python3
"""
Complexity Trends - Track complexity evolution over git history
Part of Complexity Heatmap v0.3 - ML Enhancements
"""
import sys
import subprocess
from pathlib import Path
from datetime import datetime
from statistics import mean, stdev, linear_regression
from collections import defaultdict
import json

# Import from main heatmap
from heatmap import analyze_python_file, calculate_maintenance_score, COLORS

def get_git_commits(limit=10):
    """Get recent commit hashes"""
    try:
        result = subprocess.run(
            ['git', 'log', f'--max-count={limit}', '--pretty=format:%H|%at|%s'],
            capture_output=True, text=True, check=True
        )
        commits = []
        for line in result.stdout.strip().split('\n'):
            if not line:
                continue
            hash_val, timestamp, message = line.split('|', 2)
            commits.append({
                'hash': hash_val,
                'timestamp': int(timestamp),
                'message': message
            })
        return commits
    except subprocess.CalledProcessError:
        return []

def get_file_at_commit(filepath, commit_hash):
    """Get file contents at a specific commit"""
    try:
        result = subprocess.run(
            ['git', 'show', f'{commit_hash}:{filepath}'],
            capture_output=True, text=True, check=True
        )
        return result.stdout
    except subprocess.CalledProcessError:
        return None

def analyze_file_history(filepath, commits, repo_root):
    """Analyze complexity metrics for a file across commits"""
    history = []
    temp_file = Path('/tmp/analyze_temp.py')
    
    # Get relative path from repo root
    try:
        rel_path = Path(filepath).relative_to(repo_root)
    except ValueError:
        return history
    
    try:
        for commit in commits:
            content = get_file_at_commit(str(rel_path), commit['hash'])
            if not content:
                continue
            
            # Write to temp file for analysis
            temp_file.write_text(content)
            
            metrics = analyze_python_file(temp_file)
            if metrics:
                score = calculate_maintenance_score(metrics)
                history.append({
                    'commit': commit['hash'][:7],
                    'timestamp': commit['timestamp'],
                    'message': commit['message'][:50],
                    'score': score,
                    'max_complexity': metrics['max_complexity'],
                    'code_smells': len(metrics['code_smells'])
                })
    finally:
        temp_file.unlink(missing_ok=True)
    
    return history

def calculate_trend(history):
    """
    Calculate trend direction and velocity using linear regression.
    Returns: (slope, direction, velocity)
    - slope: regression coefficient
    - direction: 'improving'/'degrading'/'stable'
    - velocity: abs rate of change per commit
    """
    if len(history) < 2:
        return 0, 'unknown', 0
    
    # Prepare data: x=commit_index (reversed for time order), y=score
    x = list(range(len(history)))
    y = [h['score'] for h in reversed(history)]
    
    # Linear regression
    slope, intercept = linear_regression(x, y)
    
    # Classify direction
    if abs(slope) < 2:  # < 2 points change per commit
        direction = 'stable'
    elif slope > 0:
        direction = 'degrading'  # Getting more complex
    else:
        direction = 'improving'  # Getting simpler
    
    velocity = abs(slope)
    
    return slope, direction, velocity

def sparkline(values, width=10):
    """Generate ASCII sparkline"""
    if not values or len(values) < 2:
        return ' ' * width
    
    min_val, max_val = min(values), max(values)
    if min_val == max_val:
        return '─' * width
    
    # Map to blocks
    blocks = ' ▁▂▃▄▅▆▇█'
    
    # Sample values to fit width
    if len(values) > width:
        step = len(values) / width
        sampled = [values[int(i * step)] for i in range(width)]
    else:
        sampled = values + [values[-1]] * (width - len(values))
    
    # Normalize and convert to blocks
    normalized = [(v - min_val) / (max_val - min_val) for v in sampled]
    spark = ''.join(blocks[min(int(n * (len(blocks) - 1)), len(blocks) - 1)] for n in normalized)
    
    return spark

def prioritize_refactoring(results_with_history):
    """
    ML-based refactoring prioritization.
    Combines multiple signals:
    - Current complexity score
    - Degradation trend (slope)
    - Change frequency (# commits touching file)
    - Code smell density
    
    Returns ranked list with priority scores.
    """
    priorities = []
    
    for r in results_with_history:
        if not r['history']:
            continue
        
        current_score = r['history'][-1]['score']
        slope = r['trend']['slope']
        velocity = r['trend']['velocity']
        commit_count = len(r['history'])
        smell_density = r['history'][-1]['code_smells']
        
        # Weighted priority score
        priority = 0
        priority += current_score * 0.4      # 40% weight on current state
        priority += max(slope, 0) * 8        # Penalty for degradation
        priority += velocity * 5             # Penalty for rapid change
        priority += commit_count * 2         # High-churn files matter
        priority += smell_density * 10       # Code smells are red flags
        
        priorities.append({
            'path': r['path'],
            'priority': priority,
            'current_score': current_score,
            'trend': r['trend']['direction'],
            'velocity': velocity,
            'commits': commit_count,
            'smells': smell_density
        })
    
    # Sort by priority (descending)
    priorities.sort(key=lambda x: x['priority'], reverse=True)
    
    return priorities

def main():
    repo_root = Path(sys.argv[1] if len(sys.argv) > 1 else '.')
    
    # Check if git repo
    if not (repo_root / '.git').exists():
        print(f"{COLORS['red']}Error: Not a git repository{COLORS['reset']}")
        return
    
    print(f"\n🕐 {COLORS['bold']}Analyzing Complexity Trends{COLORS['reset']}\n")
    print("Fetching git history...")
    
    # Get recent commits
    commits = get_git_commits(limit=10)
    if not commits:
        print(f"{COLORS['yellow']}No git history found{COLORS['reset']}")
        return
    
    print(f"Analyzing {len(commits)} commits...\n")
    
    # Analyze all Python files
    files = list(repo_root.rglob('*.py'))
    results = []
    
    for filepath in files:
        # Get current metrics
        metrics = analyze_python_file(filepath)
        if not metrics:
            continue
        
        # Get historical data
        history = analyze_file_history(filepath, commits, repo_root)
        if not history:
            continue
        
        # Calculate trend
        slope, direction, velocity = calculate_trend(history)
        
        results.append({
            'path': filepath.relative_to(repo_root),
            'history': history,
            'trend': {
                'slope': slope,
                'direction': direction,
                'velocity': velocity
            }
        })
    
    if not results:
        print(f"{COLORS['yellow']}No Python files with history found{COLORS['reset']}")
        return
    
    # Print trends table
    print(f"{'Trend':>10}  {'Sparkline':>12}  {'Now':>5}  {'Δ':>5}  {'File'}")
    print(f"{'-'*10}  {'-'*12}  {'-'*5}  {'-'*5}  {'-'*40}")
    
    for r in results:
        direction = r['trend']['direction']
        velocity = r['trend']['velocity']
        
        # Color code by direction
        if direction == 'improving':
            color = COLORS['green']
            symbol = '↓'
        elif direction == 'degrading':
            color = COLORS['red']
            symbol = '↑'
        else:
            color = COLORS['yellow']
            symbol = '→'
        
        # Get scores for sparkline
        scores = [h['score'] for h in r['history']]
        spark = sparkline(scores, width=12)
        
        current = r['history'][-1]['score']
        first = r['history'][0]['score']
        delta = current - first
        delta_str = f"{delta:+d}"
        
        print(f"{color}{symbol} {direction:8}{COLORS['reset']}  "
              f"{spark}  "
              f"{current:5d}  "
              f"{color}{delta_str:>5}{COLORS['reset']}  "
              f"{r['path']}")
    
    # Refactoring priorities
    print(f"\n🎯 {COLORS['bold']}Refactoring Priority Queue{COLORS['reset']}")
    print(f"ML-ranked files that need attention:\n")
    
    priorities = prioritize_refactoring(results)[:5]  # Top 5
    
    for i, p in enumerate(priorities, 1):
        trend_color = COLORS['red'] if p['trend'] == 'degrading' else COLORS['yellow']
        
        print(f"{COLORS['bold']}{i}.{COLORS['reset']} {p['path']}")
        print(f"   Score: {p['current_score']} | "
              f"Trend: {trend_color}{p['trend']}{COLORS['reset']} | "
              f"Velocity: {p['velocity']:.1f} | "
              f"Commits: {p['commits']} | "
              f"Smells: {p['smells']}")
        print()
    
    # Summary insights
    degrading_count = sum(1 for r in results if r['trend']['direction'] == 'degrading')
    improving_count = sum(1 for r in results if r['trend']['direction'] == 'improving')
    
    print(f"📊 {COLORS['bold']}Summary{COLORS['reset']}")
    print(f"  Files tracked: {len(results)}")
    print(f"  Degrading: {COLORS['red']}{degrading_count}{COLORS['reset']}")
    print(f"  Improving: {COLORS['green']}{improving_count}{COLORS['reset']}")
    print(f"  Stable: {COLORS['yellow']}{len(results) - degrading_count - improving_count}{COLORS['reset']}")
    print()

if __name__ == '__main__':
    main()
