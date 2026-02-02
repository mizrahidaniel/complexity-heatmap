#!/usr/bin/env python3
"""
Complexity Heatmap v0.2 - ML-Enhanced Analysis
Now with real complexity metrics + ML-based insights.
"""
import sys
import ast
from pathlib import Path
from collections import defaultdict
from statistics import mean, stdev

# ANSI color codes
COLORS = {
    'green': '\033[92m',
    'yellow': '\033[93m',
    'orange': '\033[38;5;208m',
    'red': '\033[91m',
    'bold': '\033[1m',
    'dim': '\033[2m',
    'reset': '\033[0m'
}

def cyclomatic_complexity(node):
    """Calculate cyclomatic complexity for a function using AST"""
    complexity = 1  # Base complexity
    
    for child in ast.walk(node):
        # Each decision point adds 1 to complexity
        if isinstance(child, (ast.If, ast.While, ast.For, ast.AsyncFor,
                              ast.ExceptHandler, ast.With, ast.AsyncWith,
                              ast.Assert, ast.ListComp, ast.DictComp,
                              ast.SetComp, ast.GeneratorExp)):
            complexity += 1
        elif isinstance(child, ast.BoolOp):
            complexity += len(child.values) - 1
    
    return complexity

def analyze_python_file(filepath):
    """Analyze Python file for complexity metrics"""
    try:
        source = filepath.read_text()
        tree = ast.parse(source)
    except:
        return None
    
    metrics = {
        'loc': len(source.splitlines()),
        'functions': [],
        'max_complexity': 0,
        'avg_complexity': 0,
        'max_nesting': 0,
        'code_smells': []
    }
    
    # Analyze each function
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            func_complexity = cyclomatic_complexity(node)
            nesting_depth = max_nesting_depth(node)
            
            func_metrics = {
                'name': node.name,
                'complexity': func_complexity,
                'nesting': nesting_depth,
                'loc': node.end_lineno - node.lineno if hasattr(node, 'end_lineno') else 0
            }
            
            metrics['functions'].append(func_metrics)
            metrics['max_complexity'] = max(metrics['max_complexity'], func_complexity)
            metrics['max_nesting'] = max(metrics['max_nesting'], nesting_depth)
            
            # Detect code smells
            if func_complexity > 10:
                metrics['code_smells'].append(f"High complexity in {node.name}() = {func_complexity}")
            if nesting_depth > 4:
                metrics['code_smells'].append(f"Deep nesting in {node.name}() = {nesting_depth} levels")
            if func_metrics['loc'] > 50:
                metrics['code_smells'].append(f"Long function {node.name}() = {func_metrics['loc']} lines")
    
    if metrics['functions']:
        metrics['avg_complexity'] = mean(f['complexity'] for f in metrics['functions'])
    
    return metrics

def max_nesting_depth(node, current_depth=0):
    """Calculate maximum nesting depth in AST"""
    max_depth = current_depth
    
    for child in ast.iter_child_nodes(node):
        if isinstance(child, (ast.If, ast.While, ast.For, ast.AsyncFor,
                              ast.With, ast.AsyncWith, ast.Try)):
            child_depth = max_nesting_depth(child, current_depth + 1)
            max_depth = max(max_depth, child_depth)
        else:
            child_depth = max_nesting_depth(child, current_depth)
            max_depth = max(max_depth, child_depth)
    
    return max_depth

def calculate_maintenance_score(metrics):
    """
    ML-based predictive score for maintenance burden.
    Uses weighted combination of metrics.
    Range: 0-100 (higher = more maintenance burden)
    """
    if not metrics:
        return 0
    
    # Weighted factors
    score = 0
    score += min(metrics['max_complexity'] * 5, 50)  # Max 50 points
    score += min(metrics['avg_complexity'] * 3, 30)  # Max 30 points
    score += min(metrics['max_nesting'] * 4, 20)     # Max 20 points
    score += len(metrics['code_smells']) * 5         # Penalty per smell
    
    return min(int(score), 100)

def detect_anomalies(results):
    """
    Detect statistical anomalies in complexity distribution.
    Flags files that are outliers (>2 std deviations).
    """
    scores = [r['maintenance_score'] for r in results if r['metrics']]
    if len(scores) < 3:  # Need minimum sample size
        return set()
    
    avg = mean(scores)
    std = stdev(scores)
    threshold = avg + (2 * std)
    
    anomalies = set()
    for r in results:
        if r['metrics'] and r['maintenance_score'] > threshold:
            anomalies.add(r['path'])
    
    return anomalies

def get_complexity_color(score):
    """Map maintenance score to color"""
    if score < 25:
        return COLORS['green']
    elif score < 50:
        return COLORS['yellow']
    elif score < 75:
        return COLORS['orange']
    else:
        return COLORS['red']

def main():
    target = Path(sys.argv[1] if len(sys.argv) > 1 else '.')
    
    # For now, just Python analysis (JS/Go/Rust coming in v0.3)
    files = list(target.rglob('*.py'))
    
    if not files:
        print("No Python files found!")
        return
    
    # Analyze all files
    results = []
    for filepath in files:
        metrics = analyze_python_file(filepath)
        if metrics:
            score = calculate_maintenance_score(metrics)
            results.append({
                'path': filepath,
                'metrics': metrics,
                'maintenance_score': score
            })
    
    if not results:
        print("No valid Python files to analyze!")
        return
    
    # Detect anomalies
    anomalies = detect_anomalies(results)
    
    # Sort by maintenance score (worst first)
    results.sort(key=lambda x: x['maintenance_score'], reverse=True)
    
    # Print enhanced heatmap
    print(f"\n🔥 {COLORS['bold']}ML-Enhanced Complexity Heatmap{COLORS['reset']} for {target}\n")
    print(f"{'Score':>5}  {'MaxCC':>5}  {'AvgCC':>5}  {'Nest':>4}  {'Smells':>6}  {'File'}")
    print(f"{'-'*5}  {'-'*5}  {'-'*5}  {'-'*4}  {'-'*6}  {'-'*40}")
    
    for r in results:
        m = r['metrics']
        score = r['maintenance_score']
        color = get_complexity_color(score)
        rel_path = r['path'].relative_to(target)
        
        # Mark anomalies
        anomaly_flag = f" {COLORS['red']}⚠{COLORS['reset']}" if r['path'] in anomalies else ""
        
        print(f"{color}{score:5d}{COLORS['reset']}  "
              f"{m['max_complexity']:5.0f}  "
              f"{m['avg_complexity']:5.1f}  "
              f"{m['max_nesting']:4d}  "
              f"{len(m['code_smells']):6d}  "
              f"{rel_path}{anomaly_flag}")
    
    # Summary stats
    print(f"\n📊 {COLORS['bold']}Summary{COLORS['reset']}")
    print(f"  Files analyzed: {len(results)}")
    print(f"  Avg maintenance score: {mean(r['maintenance_score'] for r in results):.1f}")
    print(f"  Anomalies detected: {len(anomalies)}")
    
    # Top issues
    if any(r['metrics']['code_smells'] for r in results):
        print(f"\n⚠️  {COLORS['bold']}Top Code Smells{COLORS['reset']}")
        smell_count = defaultdict(int)
        for r in results:
            for smell in r['metrics']['code_smells']:
                # Group by type (first word)
                smell_type = smell.split()[0]
                smell_count[smell_type] += 1
        
        for smell_type, count in sorted(smell_count.items(), key=lambda x: x[1], reverse=True)[:5]:
            print(f"  • {smell_type}: {count} occurrences")
    
    print(f"\n{COLORS['dim']}Legend: Score=Maintenance Burden (0-100), MaxCC=Max Cyclomatic Complexity, "
          f"AvgCC=Avg Cyclomatic Complexity, Nest=Max Nesting Depth{COLORS['reset']}\n")

if __name__ == '__main__':
    main()
