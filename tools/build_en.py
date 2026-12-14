#!/usr/bin/env python3
"""从中文页面生成英文版 site/en/ 喵～
改了中文文案后运行一次；哪句没有翻译会直接报错并列出来喵～"""
import pathlib, re, sys

SITE = pathlib.Path(__file__).resolve().parent.parent / 'site'
PAGES = ['index.html', 'fetch/index.html', 'games/index.html', '404.html']

# 中文 → 英文。按长度从长到短替换；英文里的撇号用 ’，不然会截断 JS 字符串喵～
T = {
  # ── 通用 ──
  '星晖科创 Xinghui Technology Innovation': 'Xinghui Technology Innovation',
  '星晖科创 XHTI': 'Xinghui XHTI',
  '星晖科创 首页': 'XHTI home',
  '星晖科创': 'Xinghui XHTI',
  '主导航': 'Main',
  '打开菜单': 'Open menu',
  '关闭菜单': 'Close menu',
  '循星光而行，做长久的事。': 'Follow the starlight. Build what lasts.',
  '© 2024–2026 星晖科创 XHTI': '© 2024–2026 Xinghui XHTI',
  '联系我们': 'Contact',
  '联系': 'Contact',
  '产品': 'Products',
  '了解': 'More',
  '关于星晖': 'About us',
  '关于': 'About',
  '首页': 'Home',
  '星晖视频': 'Xinghui Video',
  # ── 首页 ──
  '星晖科创 XHTI — 循星光而行，做长久的事': 'Xinghui XHTI — Follow the starlight, build what lasts',
  '星晖科创 XHTI 是创立于 2024 年的科技与创新工作室。旗下涵盖内部虚拟金融 Xenon、工具系列 XHTI Tools（首个工具 XHTI Fetch 星晖下载）、XHTI Games 与星晖视频，以耐心打磨作品。': 'Xinghui Technology Innovation (XHTI) is a studio founded in 2024, home of Xenon (an internal virtual bank), the XHTI Tools series (starting with XHTI Fetch), XHTI Games and Xinghui Video.',
  '登录 Xenon': 'Sign in to Xenon',
  '循星光而行，': 'Follow the starlight.',
  '做长久的事。': 'Build what lasts.',
  '星晖科创创立于 2024 年，是一间专注科技与创新的工作室。我们偏爱安静的节奏，以耐心打磨手边的数字作品与影像。': 'Founded in 2024, Xinghui is a studio for technology and innovation. We like a quiet pace, and take our time polishing the software and films we make.',
  '打开 Xenon': 'Open Xenon',
  '看看我们的产品': 'See our products',
  'Xenon 目前供星晖成员使用，账户由管理员开通。': 'Xenon is for Xinghui members. Accounts are opened by an admin.',
  'Xenon 界面示意': 'Xenon interface preview',
  '主页': 'Home',
  '卡片详情': 'Card details',
  '卡片': 'Cards',
  '交易': 'Activity',
  '限时兑换': 'Limited offer',
  '转账': 'Transfer',
  '兑换': 'Redeem',
  '星元余额': 'Star Coin balance',
  '十一月工资 +1,000 星元已到账': 'November salary: +1,000 Star Coins',
  '星元': 'coins',
  '主卡 · 4325 •••• 0031': 'Main card · 4325 •••• 0031',
  '今天 09:30 · 发工资': 'Today 09:30 · Payroll',
  '十一月工资': 'November salary',
  '转给 小林': 'To Lin',
  '昨天 · 审核中': 'Yesterday · In review',
  '活动奖励': 'Event reward',
  '11 月 26 日': 'Nov 26',
  '星晖旗下的虚拟金融机构。星元账户、虚拟卡、转账与限时兑换，都在一个地方。账户由管理员开通。': 'Xinghui’s virtual bank: Star Coin accounts, virtual cards, transfers and limited offers in one place. Accounts are opened by an admin.',
  '星晖旗下': 'From Xinghui',
  'XHTI Fetch 已发布': 'XHTI Fetch is out',
  '已上线 · 成员专用': 'Live · Members only',
  '已上线': 'Live',
  '即将推出': 'Coming soon',
  '作品与构想': 'Work and ideas',
  '不求繁多，只愿每一件都经得起时间细看。': 'Not many things. Each one made to hold up over time.',
  'Xenon Infinite 青屿卡面': 'Xenon Infinite teal card',
  '前往 Xenon': 'Go to Xenon',
  '首个工具已发布': 'First tool released',
  '星晖的工具系列。第一件是 XHTI Fetch（星晖下载）：粘贴链接就能下，内核自动挑选。': 'Our series of tools. First up is XHTI Fetch: paste a link and download, with the engine picked for you.',
  '了解 XHTI Fetch': 'Meet XHTI Fetch',
  '未来在 B 站更新，以科普、MC 与无缝剪辑，安放好奇心。': 'Coming to Bilibili: science explainers, Minecraft and seamless edits, for the curious.',
  'B 站见': 'See you on Bilibili',
  '星晖的尺度': 'How we work',
  '2024 年起，一直放在心上的三件事。': 'Three things we have kept in mind since 2024.',
  '器以致用': 'Made to be used',
  '让技术退居幕后，只把清晰、可靠与顺手留给使用它的人。': 'Technology stays backstage. What you get is clear, reliable and easy in the hand.',
  '常怀新意': 'Stay curious',
  '不困于惯例，也不盲从热潮，在试探与迭代中寻得新解。': 'Neither stuck in habit nor chasing hype, we find new answers by trying and refining.',
  '久久为功': 'Take the long view',
  '相信时间的分量，不急于求成，把看不见的细处也一并照拂。': 'Good work takes time. We look after the details nobody sees, too.',
  '微光不喧，来日方长。': 'A quiet light, a long road ahead.',
  '无论疑问、想法，或只是一声问候，都欢迎来信。': 'Questions, ideas or just a hello: write to us.',
  '写信给我们': 'Email us',
  'B 站（即将开通）': 'Bilibili (coming soon)',
  '维护中': 'Under maintenance',
  '稍后开放': 'Opening later',
  '星晖的游戏角落。首个是 Minecraft Java 版服务器，地址 mc.xhti.com.cn。': 'Xinghui’s corner for games. First up is a Minecraft Java Edition server at mc.xhti.com.cn.',
  # ── XHTI Games 页面 ──
  'XHTI Games — Minecraft 服务器': 'XHTI Games — Minecraft server',
  '星晖科创 XHTI 的 Minecraft Java 版服务器：1.21.1 Fabric，地址 mc.xhti.com.cn。这里下载整合包和懒人包。': 'The Xinghui XHTI Minecraft Java Edition server: 1.21.1 Fabric at mc.xhti.com.cn. Download the modpack and ready-made packs here.',
  '下载整合包': 'Get the modpack',
  '进服': 'Join',
  '第一个服务器': 'First server',
  '枪械、建筑、铁路和语音都装好了。下载整合包，进来一起玩。': 'Guns, building, trains and voice chat are all set up. Grab the modpack and come play.',
  '看详细教程（Wiki）': 'Full guide (Wiki, Chinese)',
  '服务器维护中': 'Server under maintenance',
  '复制地址': 'Copy address',
  '已复制': 'Copied',
  '版本': 'Version',
  'Java 版 1.21.1 Fabric': 'Java Edition 1.21.1 Fabric',
  '内存': 'Memory',
  '至少分配 3 GB': 'At least 3 GB',
  '验证': 'Account',
  '正版或 LittleSkin': 'Official or LittleSkin',
  '需要白名单': 'Whitelist required',
  '懒人包自带启动器。已经有启动器的话，只下整合包就行。': 'Ready-made packs include a launcher. If you already have one, just get the modpack.',
  '试用版': 'Beta',
  '解压后双击「开始游戏」。启动器是 PCL；也可以用 HMCL 版。': 'Unzip and double-click the .bat file. Uses the PCL launcher; the HMCL pack works too.',
  'PCL 懒人包': 'PCL pack',
  'HMCL 懒人包。要先装好 Java 21。': 'HMCL pack. Install Java 21 first.',
  'HMCL 懒人包': 'HMCL pack',
  '整合包': 'Modpack',
  '已经装了 HMCL 的话，导入这个文件就行。': 'Already have HMCL? Just import this file.',
  '懒人包还没有在实机上完整测试过，打不开的话照 ': 'The packs are not fully tested yet. If one fails, follow the ',
  'Wiki 教程': 'Wiki guide',
  ' 自己装。': ' and install by hand.',
  '安装包里不带游戏本体，第一次启动需要联网下载。': 'The game itself is not included; the first launch downloads it.',
  'XHTI 不鼓励使用盗版，能力允许的话请购买正版 Minecraft。': 'XHTI does not encourage piracy. Please buy Minecraft if you can.',
  '本站不是 Mojang 或 Microsoft 的官方网站。': 'This is not an official Mojang or Microsoft website.',
  '怎么进服': 'How to join',
  '图文步骤都在 Wiki 里。': 'Step-by-step pictures are in the Wiki (Chinese).',
  '装好游戏': 'Install',
  '用懒人包或整合包。': 'Use a ready-made pack or the modpack. ',
  '下载与安装': 'Installation',
  '登录账号': 'Sign in',
  '正版账号或 LittleSkin。': 'An official or LittleSkin account. ',
  '登录与进服': 'Sign in and join',
  '申请白名单': 'Get whitelisted',
  '把游戏角色名发到 ': 'Email your character name to ',
  # ── XHTI Fetch ──
  'XHTI Fetch 星晖下载 — 把链接交给它': 'XHTI Fetch — Just hand it the link',
  'XHTI Fetch（星晖下载）是星晖科创 XHTI Tools 系列的第一个工具：粘贴链接就能下载视频、图集和文件，多个下载内核自动挑选、失败自动换。免费，支持 Windows、macOS 和 Linux。': 'XHTI Fetch is the first of the XHTI Tools: paste a link to download videos, galleries and files. It picks the engine and switches if one fails. Free for Windows, macOS and Linux.',
  '粘贴链接就能下载视频、图集和文件，多个下载内核自动挑选、失败自动换。免费，支持 Windows、macOS 和 Linux。': 'Paste a link to download videos, galleries and files. Engines are picked and swapped automatically. Free for Windows, macOS and Linux.',
  '星晖下载': 'Xinghui Downloader',
  '下载 XHTI Fetch': 'Get XHTI Fetch',
  '系列第一件': 'First in the series',
  '粘贴链接就能下。视频、图集、文件都行，不用选内核：它会按网址挑最合适的那个，一个不行就换下一个。': 'Paste a link and it downloads: videos, galleries, files. No engine to choose. It picks the best one for the site, and tries the next if that fails.',
  '下载 Windows 版': 'Download for Windows',
  '下载 macOS 版': 'Download for macOS',
  '下载 Linux 版': 'Download for Linux',
  '其他系统和浏览器插件': 'Other systems and extension',
  'XHTI Fetch 界面示意': 'XHTI Fetch interface preview',
  '粘贴链接，可以一次粘贴多个': 'Paste one or more links',
  '最高画质': 'Best quality',
  '自动选内核': 'Auto engine',
  '把链接交给它': 'Just hand it the link',
  '剩下的事，它来安排。': 'It takes care of the rest.',
  '内置的下载内核：yt-dlp、lux、gallery-dl、N_m3u8DL-RE、aria2': 'Download engines: yt-dlp, lux, gallery-dl, N_m3u8DL-RE, aria2',
  '内核自动接力': 'Engine relay',
  '五个下载内核，按网址排好先后。一个失败，自动交给下一个。': 'Five engines, ordered for each site. If one fails, the next takes over.',
  '登录一次就好': 'Sign in once',
  '在软件里的浏览器登录网站，点「保存登录」，以后下载自动带上，比如 B 站高清。': 'Sign in with the built-in browser and save it. Later downloads use that login, for HD on Bilibili and more.',
  '嗅探视频地址': 'Find video links',
  '在内置浏览器里播放视频，页面里的 m3u8、mp4 地址会自动列出来。': 'Play a video in the built-in browser and its m3u8 and mp4 addresses are listed for you.',
  '剪辑友好': 'Editor friendly',
  '同样画质优先 H.264，剪辑软件和 Windows 播放器直接能打开。': 'Prefers H.264 at the same quality, so editors and Windows players just open it.',
  '多线程更快': 'Faster with threads',
  '自带 aria2，多线程下载。同一个 B 站视频，从几百 KB/s 提到几十 MB/s。': 'aria2 downloads in parallel. One Bilibili video went from hundreds of KB/s to tens of MB/s.',
  '浏览器插件': 'Browser extension',
  '在 Chrome、Edge 里点一下就把当前网页交给它，还能同步浏览器里的登录。': 'One click in Chrome or Edge sends the current page over, and can sync your browser login.',
  '安装包已自带常用内核，装好就能用。': 'Common engines are bundled, so it works right after install.',
  '最新版本 v': 'Latest version v',
  '，免费使用。': ', free to use. ',
  '免费使用。': 'Free to use. ',
  ' · 免费': ' · Free',
  '免费': 'Free',
  '自带 aria2': 'aria2 included',
  'Windows 10 / 11，64 位。安装版双击就装好；免安装版解压就能用，适合放 U 盘。': 'Windows 10 / 11, 64-bit. Run the installer, or unzip the portable build and carry it on a USB stick.',
  '安装版 .exe': 'Installer .exe',
  '免安装版 .zip': 'Portable .zip',
  'M 芯片 / Intel 通用': 'Apple silicon / Intel',
  '打开 .dmg，把 XHTI Fetch 拖进「应用程序」。第一次打开时右键点它 →「打开」。': 'Open the .dmg and drag XHTI Fetch into Applications. The first time, right-click it and choose Open.',
  '下载 .dmg': 'Download .dmg',
  '下载 .tar.gz': 'Download .tar.gz',
  '下载 .zip': 'Download .zip',
  '解压后运行 ': 'Unpack and run ',
  '。暂时没有内置浏览器，可以用浏览器插件同步登录；aria2 用系统的软件包管理器安装。': '. No built-in browser yet (use the extension to sync logins). Install aria2 with your package manager.',
  '解压到一个不会删的文件夹，在扩展程序页面打开「开发者模式」，点「加载已解压的扩展程序」选它，再用程序里的 6 位配对码配对。': 'Unzip to a folder you will keep. On the extensions page turn on Developer mode, choose Load unpacked, then pair with the 6-digit code from the app.',
  '下载走星晖的中转，国内也能比较快；也可以去 ': 'Downloads go through our mirror, which is faster in mainland China. You can also use the ',
  'GitHub 发布页': 'GitHub releases page',
  ' 下载，源码同样公开在 GitHub。': '. The source code is on GitHub too.',
  '安装包暂时没有付费的代码签名：Windows 可能提示「已保护你的电脑」，点「更多信息 → 仍要运行」；Mac 如果提示「已损坏」，在终端运行 ': 'The builds are not code-signed yet. If Windows says it protected your PC, choose More info → Run anyway. If a Mac says the app is damaged, run this in Terminal: ',
  '程序会自己检查新版本，有新版时「设置」图标上会出现小红点。': 'The app checks for updates and shows a red dot on Settings when there is one.',
  '请只下载你有权保存的内容，仅供个人学习和参考。XHTI Fetch 不会、也不能破解带 DRM 加密的内容。': 'Only download what you have the right to keep, for personal study and reference. XHTI Fetch does not and cannot break DRM.',
  '登录信息只保存在你自己的电脑上，不会上传到任何地方。各下载内核是独立的开源程序，版权归原作者。': 'Logins stay on your own computer and are never uploaded. Each engine is a separate open-source program owned by its authors.',
  '有问题或建议，写信到 ': 'Questions or suggestions: ',
  'XHTI Fetch 源码': 'XHTI Fetch source',
  '【4K】秋天的西湖，一镜到底': '[4K] West Lake in autumn, one take',
  '✓ 已完成': '✓ Done',
  '准备中': 'Preparing',
  '还剩 ': 'ETA ',
  ' 秒': ' s',
  '浏览器': 'Browser',
  '设置': 'Settings',
  '功能': 'Features',
  '下载': 'Download',
  '</a>。</li>': '</a></li>',
  '</code>。</li>': '</code></li>',
  # ── 404 ──
  '页面不存在 — 星晖科创 XHTI': 'Page not found — Xinghui XHTI',
  '这颗星星走丢了': 'This star got lost',
  '你要找的页面不存在，或者已经搬走了。': 'The page you want does not exist, or has moved.',
  '回到首页': 'Back home',
}

CJK = re.compile(r'[　-〿一-鿿＀-￯]')

def strip_comments(s):
    s = re.sub(r'/\*.*?\*/|<!--.*?-->', '', s, flags=re.S)
    return re.sub(r'(?m)(^|\s)//\s.*$', '', s)

missing = []
for page in PAGES:
    s = strip_comments((SITE / page).read_text(encoding='utf-8'))
    # 站内链接指向英文版（canonical / og:url 也一起换）喵～
    s = re.sub(r'href="/(fetch/|games/|#[a-z]+)?"', lambda m: f'href="/en/{m[1] or ""}"', s)
    # 语言切换链接单独处理，不参与翻译喵～
    s = re.sub(r'(<a [^>]*data-lang[^>]*href=")/en(/[^"]*"[^>]*>)English(</a>)',
               lambda m: m[1] + m[2].replace('hreflang="en" lang="en"', 'hreflang="zh-CN" lang="zh-CN"') + '@@ZH@@' + m[3], s)
    s = re.sub(r'(rel="canonical" href="|property="og:url" content=")https://www\.xhti\.com\.cn/', r'\1https://www.xhti.com.cn/en/', s)
    for zh in sorted(T, key=len, reverse=True):
        s = s.replace(zh, T[zh])
    left = sorted({l.strip()[:90] for l in s.splitlines() if CJK.search(l)})
    missing += [f'{page}: {l}' for l in left]
    s = s.replace('<html lang="zh-CN">', '<html lang="en">').replace('content="zh_CN"', 'content="en_US"')
    s = re.sub(r'--serif: [^;]+;', '--serif: "New York", ui-serif, Georgia, serif;', s)
    s = s.replace('@@ZH@@', '中文')
    if page == 'index.html':   # 英文标题更长，字号收一点喵～
        s = s.replace('</style>', '  .hero h1 { font-size: clamp(2.25rem, 4.2vw, 3.5rem); }\n</style>')
    out = SITE / 'en' / page
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(s, encoding='utf-8')

if missing:
    sys.exit('这些地方还没有翻译喵～\n' + '\n'.join(missing))
print('英文版已生成到 site/en/ 喵～')
