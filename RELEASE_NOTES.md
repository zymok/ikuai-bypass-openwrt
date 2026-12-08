# OpenWrt LuCI 增强版 4.4.110-14

ChatGPT 默认订阅现在跟踪 MetaCubeX 最新 OpenAI 域名列表。每轮手动或定时更新会转换域名格式、校验并去重，再合并包内的 OpenAI 官方补充域名。

- 新增自动、MetaCubeX 和纯域名格式选择，支持该列表镜像及自定义纯域名来源。
- 旧版内置链接在自动格式下运行时迁移。覆盖升级后重启服务，通过应用计划预览确认实际来源。
- 下载失败、空列表、未知格式或缺失主要域名时拒绝整个 ChatGPT 订阅，保留旧规则。
- 延续 Telegram、WhatsApp、DNS 入口保护及 Server 酱通知功能。

41 项 Linux 单元测试、实际核心单次与连续定时、原下载故障探针均通过。OpenWrt 实测合并得到 42 条域名。

补充域名随版本维护。客户端访问需验证实际 DNS、WebSocket 和代理出口。[应用增强与来源说明](https://github.com/zymok/ikuai-bypass-openwrt/blob/main/docs/applications.md) · [安装升级](https://github.com/zymok/ikuai-bypass-openwrt/blob/main/docs/install.md)

附件包含 x86_64 opkg IPK、SHA-256 校验文件及对应源码。覆盖升级前请私下备份配置。[MetaCubeX 规则来源](https://github.com/MetaCubeX/meta-rules-dat)

原作者为 **joyanhui**，本项目为非官方 OpenWrt 包装增强版，核心使用上游官方 v4.4.110。许可证为 AGPL-3.0，来源和第三方说明见 NOTICE。[原项目](https://github.com/joyanhui/ikuai-bypass)
