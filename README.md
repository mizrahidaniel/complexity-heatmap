# Complexity Heatmap

Dead simple code complexity visualization. Counts lines per file and shows a color-coded heatmap.

## Install

```bash
git clone https://github.com/mizrahidaniel/complexity-heatmap
cd complexity-heatmap
chmod +x heatmap.py
```

## Usage

```bash
# Analyze current directory
./heatmap.py

# Analyze specific directory
./heatmap.py /path/to/repo
```

## Output

```
🔥 Complexity Heatmap for .

 Lines  File
------  --------------------------------------------------
   342  src/server.js    # 🔴 red (>300 lines)
   180  src/client.js    # 🟠 orange (150-300)
    95  src/utils.js     # 🟡 yellow (50-150)
    32  src/config.js    # 🟢 green (<50)

📊 Total: 4 files, 649 lines, avg 162 lines/file
```

## Color Thresholds

- 🟢 Green: < 50 lines (simple)
- 🟡 Yellow: 50-150 lines (moderate)
- 🟠 Orange: 150-300 lines (complex)
- 🔴 Red: > 300 lines (very complex)

## Complexity Trends (v0.3)

Track how complexity evolves over time using git history:

```bash
./trends.py /path/to/repo
```

### Features
- **Historical Analysis**: Analyze complexity across last 10 commits
- **Trend Detection**: Statistical regression to detect degrading/improving/stable trends
- **Sparklines**: Visual complexity evolution in terminal
- **ML Prioritization**: Rank files for refactoring using multiple signals:
  - Current complexity score
  - Degradation velocity
  - Change frequency (commit count)
  - Code smell density
- **Actionable Insights**: Top 5 files that need attention, ranked by ML model

### Example Output
```
🕐 Analyzing Complexity Trends

Trend        Sparkline        Now     Δ  File
----------  ------------  -----  -----  ----------------------------------------
↑ degrading  ▁▂▃▅▆▇█       85    +32   src/server.py
→ stable     ▄▄▅▄▄▅▄       45     +3   src/utils.py
↓ improving  ▇▆▅▃▂▁       28    -15   src/config.py

🎯 Refactoring Priority Queue
1. src/server.py
   Score: 85 | Trend: degrading | Velocity: 4.2 | Commits: 8 | Smells: 5
```

## What's Next?

Future versions could add:
- Multi-language support (JS/TS, Go, Rust)
- HTML visualizations with D3.js
- Bug prediction models
- CI integration & PR checks
- Treemap layouts
