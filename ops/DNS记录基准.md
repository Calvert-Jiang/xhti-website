# xhti.com.cn DNS 记录基准（2026-12-15 核对，DNSPod 共 17 条）

> 2026-12-15：EdgeOne 已切到 NS 接入模式，并已按本表建好 11 条记录（6 条加速 CNAME + 2 MX + SPF + QQ 验证 CNAME + SRV），但域名注册商处的 NS 还没改，线上解析仍在 DNSPod。EdgeOne 要求的 NS：ns1.qeodns.com、ns2.qeodns.com。
> 2026-11-29 试过切 EdgeOne NS 接入，因根域名加速会影响邮箱，已放弃并切回 DNSPod 托管接入；DNS 仍以 DNSPod 为准喵～

切换 NS 前，EdgeOne 里必须有和下面一模一样的记录喵～

| 主机记录 | 类型 | 记录值 | MX 优先级 | 用途 |
| --- | --- | --- | --- | --- |
| xenon | CNAME | xenon.xhti.com.cn.eo.dnse0.com. | | Xenon 客户网页（EdgeOne 加速） |
| _dnsauth.xenon | TXT | 202611231145490z6iw0tsflkjt0zahz20wky1lqbs5xs6s56648gmliifo7pl9h | | EdgeOne 证书验证 |
| api | CNAME | api.xhti.com.cn.eo.dnse0.com. | | Supabase 代理（不缓存） |
| _dnsauth.api | TXT | 202611231341041v65y1rny3t667w8606ah2lslda7g6mv1m4vsm8cjpkvvxg1yz | | EdgeOne 证书验证 |
| @ | MX | mxbiz1.qq.com. | 5 | 腾讯企业邮收信 |
| @ | MX | mxbiz2.qq.com. | 10 | 腾讯企业邮收信 |
| @ | TXT | v=spf1 include:spf.mail.qq.com ~all | | 发信 SPF |
| qqmail1a087078 | CNAME | mail.qq.com. | | 企业邮域名验证（不要加速） |
| www | CNAME | www.xhti.com.cn.eo.dnse0.com. | | 官网（EdgeOne 加速） |
| _dnsauth.www | TXT | 202611271325163h6ue4seeplelus1jn7m6jq03qtwnyuvbua99do6sho0vtc9x2 | | EdgeOne 证书验证 |
| staff | CNAME | staff.xhti.com.cn.eo.dnse0.com. | | 星晖员工系统（EdgeOne 加速，源站 xhti-staff.pages.dev） |
| _dnsauth.staff | TXT | 20261128094620483sac5vcxnu1knyugf13ufpu2ocu6ea4c0nmodufg6nyrcypt | | EdgeOne 证书验证 |
| _dnsauth.dl | TXT | 2026120412040900zi0h2c5pr5ig8tqp21zw0av57372ra2puvi406b3onjzolby | | EdgeOne 证书验证 |
| dl | CNAME | dl.xhti.com.cn.eo.dnse0.com. | | XHTI Fetch 下载（EdgeOne 加速，源站 xhti-dl Worker，2026-12-05 加） |
| wiki | CNAME | wiki.xhti.com.cn.eo.dnse0.com. | | MC Wiki（EdgeOne 加速，源站 xhti-wiki.pages.dev，2026-12-14 加） |
| _dnsauth.wiki | TXT | 202612131419502pd17h3qujabam5nmvwa075jp03uc0fvak20diuurjvr7n8php | | EdgeOne 证书验证 |
| _minecraft._tcp.mc | SRV | 0 5 29349 nbc.rainplay.cn. | | MC 服务器（雨云直连，不经 EdgeOne；雨云换端口要同步改，2026-12-13 加） |

TXT 记录值是从截图抄的，对照时以 DNSPod 控制台为准喵～
NS 接入后 xenon / api / www 会变成 EdgeOne 自己的加速记录（不再是指向 eo.dnse0.com 的 CNAME），另外新增根域名 @ 加速，源站 xhti-website.pages.dev，回源 Host 同源站喵～
