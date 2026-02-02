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

## What's Next?

This is v0.1 - the absolute MVP. Future versions could add:
- Cyclomatic complexity (not just LOC)
- AST-based metrics
- ML predictions
- HTML visualizations
- Git history tracking

But first: ship something that works. ✅
