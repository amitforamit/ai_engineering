#!/usr/bin/env bash
# Clone the AI FDE course repo into course-repo/, or fetch its latest updates.
set -euo pipefail
cd "$(dirname "$0")"
if [ -d course-repo/.git ]; then
  git -C course-repo fetch origin
  echo "Fetched the latest course updates. Your files are unchanged."
  echo "To bring them into your copy: commit your work, then run  git pull  inside course-repo"
else
  git clone https://github.com/ed-donner/undercover course-repo
  echo "Done. Next: open course-repo in VS Code and run  uv sync"
fi
