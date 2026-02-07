# 🛠️ Tool Setup Guide

> **Everything you need installed and configured before starting the DSA guide.**

---

## Quick Start (TL;DR)

```bash
# 1. Check Python
python3 --version   # Need 3.10+

# 2. Clone and enter the guide
cd /path/to/dsa-essentials/dsa-guide

# 3. Create virtual environment
python3 -m venv .venv
source .venv/bin/activate

# 4. Install optional helpers
pip install ipython matplotlib pytest

# 5. Verify
python3 01-foundations/examples/loop-invariant-demo.py

# 6. Open in VS Code
code .
```

If all of that worked, you're ready. Read on for details.

---

## 1. Python Setup

### Check Your Version

```bash
python3 --version
```

You need **Python 3.10 or higher**. The examples use modern syntax like:
- Match statements (`match/case`) in a few places
- Type hints (`list[int]`, `dict[str, int]`)
- Walrus operator (`:=`) occasionally
- F-strings everywhere

### Installation by OS

<details>
<summary><strong>🐧 Ubuntu / Debian</strong></summary>

```bash
sudo apt update
sudo apt install python3 python3-pip python3-venv

# If you need a newer version:
sudo add-apt-repository ppa:deadsnakes/ppa
sudo apt install python3.12 python3.12-venv
```
</details>

<details>
<summary><strong>🎩 Fedora / RHEL</strong></summary>

```bash
sudo dnf install python3 python3-pip
```
</details>

<details>
<summary><strong>🍎 macOS</strong></summary>

```bash
# Install Homebrew first if you haven't:
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Then install Python:
brew install python@3.12

# Verify:
python3 --version
```
</details>

<details>
<summary><strong>🪟 Windows</strong></summary>

1. Download from [python.org/downloads](https://www.python.org/downloads/)
2. **Check "Add Python to PATH"** during installation
3. Open PowerShell and verify: `python --version`

Alternatively, use **Windows Subsystem for Linux (WSL)** for a better terminal experience:
```powershell
wsl --install
# Then follow the Ubuntu instructions inside WSL
```
</details>

### Virtual Environment

Always use a virtual environment to keep dependencies isolated:

```bash
cd /path/to/dsa-essentials/dsa-guide

# Create
python3 -m venv .venv

# Activate
source .venv/bin/activate          # Linux / macOS
# .venv\Scripts\activate           # Windows PowerShell
# .venv\Scripts\activate.bat       # Windows CMD

# Verify it's active (should show .venv path)
which python3

# Deactivate when done
deactivate
```

💡 **Tip:** Add `.venv/` to `.gitignore` so you don't commit the environment.

---

## 2. VS Code Setup

### Installation

Download from [code.visualstudio.com](https://code.visualstudio.com/) or:

```bash
# Ubuntu/Debian (snap)
sudo snap install code --classic

# macOS (Homebrew)
brew install --cask visual-studio-code
```

### Essential Extensions

Install from the command palette (`Ctrl+Shift+P` → "Install Extensions") or terminal:

```bash
# Python support (syntax, debugging, IntelliSense)
code --install-extension ms-python.python

# Fast type-checking and autocomplete
code --install-extension ms-python.vscode-pylance

# Render Mermaid diagrams in Markdown preview
code --install-extension bierner.markdown-mermaid

# Run code with a single click
code --install-extension formulahendry.code-runner

# Show errors inline as you type
code --install-extension usernamehw.errorlens
```

### Nice-to-Have Extensions

```bash
# Better bracket colorization and guides
code --install-extension oderwat.indent-rainbow

# Git history visualization
code --install-extension mhutchie.git-graph

# Markdown linting
code --install-extension DavidAnson.vscode-markdownlint

# Todo highlighting
code --install-extension wayou.vscode-todo-highlight
```

### Workspace Settings

Create `.vscode/settings.json` in the `dsa-guide` directory:

```json
{
    "python.defaultInterpreterPath": "${workspaceFolder}/.venv/bin/python3",
    "python.analysis.typeCheckingMode": "basic",
    "editor.fontSize": 14,
    "editor.tabSize": 4,
    "editor.wordWrap": "on",
    "editor.rulers": [80, 120],
    "editor.formatOnSave": true,
    "markdown.preview.fontSize": 14,
    "files.autoSave": "afterDelay",
    "files.autoSaveDelay": 1000,
    "terminal.integrated.scrollback": 10000
}
```

---

## 3. Terminal & Shell

### Basic Commands You'll Use Constantly

```bash
# Navigate to a section
cd 04-linear-data-structures/examples/

# Run a Python file
python3 stack-using-array.py

# Run and stay in interactive mode (explore functions afterward)
python3 -i stack-using-array.py

# Go back to guide root
cd /path/to/dsa-essentials/dsa-guide

# Find a file
find . -name "*.py" | grep "sort"

# Search inside files
grep -r "def merge_sort" --include="*.py"
```

### Shell Aliases (Optional, add to ~/.bashrc or ~/.zshrc)

```bash
# Quick navigation
alias dsa="cd /path/to/dsa-essentials/dsa-guide"

# Run Python in interactive mode by default
alias pyi="python3 -i"

# Run with verbose output
alias pyv="python3 -v"

# Quick search in guide
dsafind() { find /path/to/dsa-essentials/dsa-guide -name "*$1*"; }
dsagrep() { grep -r "$1" /path/to/dsa-essentials/dsa-guide --include="*.py" --include="*.md"; }
```

---

## 4. Optional Python Packages

### IPython — Better Interactive Shell

```bash
pip install ipython
```

**Why:** Tab completion, syntax highlighting, `%timeit` for benchmarking, `%pdb` for debugging.

```bash
ipython

In [1]: %timeit sorted([5,3,1,4,2])
# 543 ns ± 12.3 ns per loop

In [2]: from collections import deque
In [3]: d = deque([1,2,3])
In [4]: d?   # Quick documentation
```

### Matplotlib — Visualize Performance

```bash
pip install matplotlib
```

**Why:** Plot algorithm runtimes to see O(n) vs O(n²) visually.

```python
import matplotlib.pyplot as plt
import time

sizes = [100, 500, 1000, 5000, 10000]
times = []

for n in sizes:
    data = list(range(n, 0, -1))
    start = time.perf_counter()
    sorted(data)  # Replace with your algorithm
    times.append(time.perf_counter() - start)

plt.plot(sizes, times, 'o-')
plt.xlabel('Input Size (n)')
plt.ylabel('Time (seconds)')
plt.title('Algorithm Performance')
plt.grid(True)
plt.savefig('performance.png')
plt.show()
```

### Pytest — Write Your Own Tests

```bash
pip install pytest
```

**Why:** Verify your implementations are correct.

```python
# test_my_sort.py
from my_sort import merge_sort

def test_empty():
    assert merge_sort([]) == []

def test_sorted():
    assert merge_sort([1, 2, 3]) == [1, 2, 3]

def test_reverse():
    assert merge_sort([3, 2, 1]) == [1, 2, 3]

def test_duplicates():
    assert merge_sort([3, 1, 3, 1]) == [1, 1, 3, 3]
```

Run with: `pytest test_my_sort.py -v`

### Graphviz — Render Trees and Graphs

```bash
# Python package
pip install graphviz

# System package (required)
sudo apt install graphviz          # Ubuntu/Debian
brew install graphviz              # macOS
```

**Why:** Automatically render tree and graph visualizations.

```python
from graphviz import Digraph

dot = Digraph()
dot.node('A', '10')
dot.node('B', '5')
dot.node('C', '15')
dot.edge('A', 'B', 'left')
dot.edge('A', 'C', 'right')
dot.render('bst', format='png', view=True)
```

---

## 5. Debugging Setup

### VS Code Debugger

Create `.vscode/launch.json`:

```json
{
    "version": "0.2.0",
    "configurations": [
        {
            "name": "Run Current File",
            "type": "debugpy",
            "request": "launch",
            "program": "${file}",
            "console": "integratedTerminal"
        },
        {
            "name": "Run Current File (Interactive)",
            "type": "debugpy",
            "request": "launch",
            "program": "${file}",
            "console": "integratedTerminal",
            "args": ["-i"]
        }
    ]
}
```

**How to use:**
1. Open any `.py` file
2. Set breakpoints by clicking the gutter (left of line numbers)
3. Press `F5` to start debugging
4. Step through code with `F10` (step over) / `F11` (step into)
5. Watch variables in the Debug panel

### Python's Built-in Debugger (pdb)

```python
# Add this line anywhere in your code to pause execution:
import pdb; pdb.set_trace()

# Or use breakpoint() in Python 3.7+:
breakpoint()
```

**Useful pdb commands:**
| Command | Action |
|---------|--------|
| `n` | Next line |
| `s` | Step into function |
| `c` | Continue to next breakpoint |
| `p <expr>` | Print expression |
| `l` | List code around current line |
| `q` | Quit debugger |

---

## 6. Diagram Viewing

### Mermaid Diagrams

Many READMEs contain Mermaid diagrams like:

```mermaid
graph TD
    A[Array] --> B[Stack]
    A --> C[Queue]
    B --> D[DFS]
    C --> E[BFS]
```

**Viewing options:**

| Method | How |
|--------|-----|
| **VS Code** | Install "Markdown Preview Mermaid Support" → `Ctrl+Shift+V` to preview |
| **GitHub** | Mermaid renders natively in GitHub Markdown |
| **Online** | Paste into [mermaid.live](https://mermaid.live) |
| **CLI** | `npm install -g @mermaid-js/mermaid-cli` → `mmdc -i file.md -o output.png` |

### ASCII Diagrams

ASCII art diagrams render correctly in any monospace font. Make sure your editor uses a monospace font (VS Code does by default).

---

## 7. Git Setup (Optional but Recommended)

Track your progress and experiments with Git:

```bash
cd /path/to/dsa-essentials/dsa-guide
git init
echo ".venv/" >> .gitignore
echo "__pycache__/" >> .gitignore
echo "*.pyc" >> .gitignore
git add .
git commit -m "Initial DSA guide setup"
```

**Workflow for your experiments:**

```bash
# Create a branch for your practice work
git checkout -b my-solutions

# After implementing something
git add my-implementation.py
git commit -m "Implement merge sort from scratch"

# Switch back to the original guide
git checkout main
```

---

## 8. Verification Checklist

Run through this checklist to make sure everything works:

```bash
# ✅ Python version
python3 --version
# Expected: Python 3.10+

# ✅ Virtual environment
source .venv/bin/activate
which python3
# Expected: .../dsa-guide/.venv/bin/python3

# ✅ Run a foundation example
python3 01-foundations/examples/loop-invariant-demo.py
# Expected: Output showing insertion sort with invariant checks

# ✅ Run a data structure example
python3 04-linear-data-structures/examples/stack-using-array.py
# Expected: Stack operations, balanced brackets, postfix evaluation

# ✅ Interactive mode
python3 -i 04-linear-data-structures/examples/stack-using-array.py
# Then type: s = Stack(5); s.push(42); print(s.peek())
# Expected: 42

# ✅ IPython (optional)
ipython
# Expected: Interactive shell with syntax highlighting

# ✅ VS Code Markdown preview
# Open any README.md → Ctrl+Shift+V → Mermaid diagrams should render

# ✅ Debugger
# Open any .py file → set a breakpoint → press F5 → should pause at breakpoint
```

**All checks passed? You're ready to start [Week 1 of the Learning Plan](LEARNING-PLAN.md)!**

---

*Part of the [DSA Essentials Guide](README.md).*
