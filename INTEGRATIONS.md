# 网站功能配置

## 音乐

把获得授权、可公开播放的音频命名为 `music.mp3`，放入 `assets/`。主页播放器只会在访客点击后播放，不自动播放。

## Blender 3D 主视觉

主页读取 `assets/jeana-studio.glb`，通过 `<model-viewer>` 展示并允许访客拖动旋转。该交互组件从 unpkg CDN 加载；没有网络时会显示本地 SVG 海报。将 Blender 导出的 GLB 放在指定路径即可接入。

## Giscus 留言板

1. 在 `kanako-May/Jeana-blog` 的 Settings 中启用 Discussions，并安装 Giscus GitHub App。
2. 打开 [giscus.app](https://giscus.app/)，选择此仓库和 `Announcements` 分类，复制生成的 Repository ID 和 Category ID。
3. 在 `index.html` 中，把 `giscusRepoId` 和 `giscusCategoryId` 的占位字符串替换成生成的值。不要在网站中放任何访问令牌。

访客需要 GitHub 账号授权 Giscus 才能留言；讨论由仓库维护者管理。

## GoatCounter 访问统计

1. 在 [GoatCounter](https://www.goatcounter.com/) 创建站点，站点代码需与 Pages 域名区分开。
2. 把 `index.html` 中 `goatCounterSite` 的 `YOUR_GOATCOUNTER_SITE` 换成实际站点代码（不要加域名后缀）。
3. 统计会记录页面访问；管理者在 GoatCounter 站点后台查看数据。

当前代码不会在公开网页中嵌入 GoatCounter API 密钥。

## 发布笔记

在主页打开“写一篇新笔记”，下载 Markdown 文件和更新后的 `notes.json`。把 Markdown 放入 `notes/`，用新 `notes.json` 替换仓库根目录同名文件，然后提交到 `main`。不要把密码或 GitHub token 写进网页。
