# 星晖科创 XHTI 官网

`https://www.xhti.com.cn` 的源码，纯静态网页，不需要构建喵～根域名 `xhti.com.cn` **不解析网页**（2026-11-29 决定），正式网址、分享图、sitemap 都用 www 喵～

原因：根域名上有企业邮的 MX / SPF喵～
- DNSPod 的 CNAME 展平要付费套餐喵～
- EdgeOne NS 接入试过：开根域名加速会暂停 MX / SPF；官方文档也说根域名 CNAME 与 MX 并存会让邮箱「收信时好时坏」喵～所以已切回 DNSPod 托管接入喵～
- 以后真要根域名，只考虑付费的 DNSPod CNAME 展平，不要在根域名直接加 CNAME喵～

## 目录

```text
site/            要发布的网站（部署时只传这个文件夹）
  index.html     首页
  fetch/         XHTI Fetch（星晖下载）介绍和下载页 /fetch/
  404.html       找不到页面时显示
  assets/        官方标志：logo_plain.svg（浅底）、logo_gold.svg（深底）、icon_gold.svg（App 图标）
  og.png         分享预览图 1200×630（由 tools/make_og.sh 生成）
  apple-touch-icon.png
  robots.txt / sitemap.xml
  _headers       Cloudflare Pages 响应头（网页 no-cache，图片缓存一天）
dl/             下载服务 dl.xhti.com.cn（独立 Cloudflare Worker xhti-dl）：从 GitHub 发布页取安装包，经 EdgeOne 缓存发给用户，国内更快
tools/
  og.html        分享预览图模板
  make_og.sh     用本机 Chrome 截图生成 site/og.png
styles/          早期风格样稿 A～E，只做参考，不发布
index.html       样稿入口页
```

## 多语言

中文页面是原稿；英文版在 `site/en/`，由 `tools/build_en.py` 生成，**不要手改**喵～ 改了中文文案就在脚本的字典里补上翻译再运行一次（漏译会报错），`tools/deploy.sh` 也会自动跑它喵～

## 本地预览

```bash
python3 -m http.server 8791 --directory site
```

然后打开 `http://localhost:8791` 喵～

下载服务单独发布：`cd dl && npx wrangler deploy`；EdgeOne 里 `dl.xhti.com.cn` 回源到 `xhti-dl.qie99pkq.workers.dev`（回源 HOST 用源站域名，模版「大文件下载」）喵～

## 发布

```bash
tools/deploy.sh
```

- Cloudflare Pages 项目：`xhti-website`，地址 `https://xhti-website.pages.dev`（国内打不开，国内走 EdgeOne）喵～
- 正式域名 `xhti.com.cn` 由腾讯 EdgeOne 回源到 `xhti-website.pages.dev`（回源 Host 同源站），和 Xenon 的做法一样喵～

## 注意

- XHTI Fetch 发新版时网站不用改：下载服务会自动找 GitHub 上最新的 Release；但文件名要保持 `XHTI-Fetch-<版本>-` 加 `windows-x64-setup.exe` / `windows-x64-portable.zip` / `macos-universal.dmg` / `linux-x64.tar.gz` / `browser-extension.zip` 的格式（见 `dl/worker.js` 的 KINDS）喵～
- 下载中转只转发 `Calvert-Jiang/xhti-fetch` 的发布文件，不是通用代理；GitHub 账号改名或仓库搬家时要改 `dl/worker.js` 里的 `REPO` 喵～

- 官方标志只用 `site/assets/` 里的文件，来自 Xenon 项目的 `assets/brand/`；不要自己画，也不要用 Xenon 的 `design_preview/`（那是旧草稿）喵～
- 网页里的资源都用根路径（`/assets/...`），这样 404 页在任何路径下都能找到图片喵～
- 文案定稿于 2026-11-28（由 Gemini 按 `copy/给Gemini的文案需求.md` 撰写），改文案时同步改 `tools/og.html` 并重新生成 `og.png` 喵～

## 许可

见 [LICENSE](LICENSE)喵～
- 代码（HTML / CSS / JS / 脚本）用 MIT 协议喵～
- 星晖科创 / XHTI / Xenon 的名字、标志、图标，以及网站上的文字和图片，保留所有权利，不能拿去直接用喵～

## XHTI Games

- 页面：`site/games/index.html`（英文版由 `tools/build_en.py` 生成）
- 下载文件在 R2 桶 `xhti-mc`，地址 `https://dl.xhti.com.cn/mc/<文件名>`；更新要换新文件名
- 详细教程是另一个站：wiki.xhti.com.cn（源文件在 `XHTI Games/Minecraft Server/wiki/`）
