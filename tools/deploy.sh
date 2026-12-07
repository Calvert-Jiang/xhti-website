#!/bin/zsh
# 把 site/ 发布到 Cloudflare Pages 项目 xhti-website（生产分支 main）喵～
# 第一次需要先 npx wrangler login；Pages 项目已经建好，不要再用 wrangler 新建（新版 wrangler 会改建成 Worker）喵～
set -e
cd "$(dirname "$0")/.."
python3 tools/build_en.py   # 英文版跟着中文页面重新生成喵～
if [[ -n "$(git status --porcelain)" ]]; then
  echo "还有没提交的改动，先提交再发布喵～" >&2; exit 1
fi
npx -y wrangler@latest pages deploy site --project-name xhti-website --branch main \
  --commit-hash "$(git rev-parse HEAD)" --commit-message "$(git log -1 --format=%s)" --commit-dirty=false
