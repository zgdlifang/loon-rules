# 映匣媒体徽章包

海报角标样式的映匣媒体徽章包：半透明黑底白字，4K / 8K / Dolby Vision / Atmos 金色突出。共 40 个徽章，按分辨率、HDR、编码、色深、帧率、音频、声道、片源、语言字幕分组排序，最多显示八个。

## 使用

在映匣的媒体徽章设置里，把徽章包地址填为：

```
https://cdn.jsdelivr.net/gh/zgdlifang/loon-rules@main/yingxia-badges/badges.json
```

## 重新生成

徽章图片和 `badges.json` 由 `generate.py` 生成，推送到仓库后由 GitHub Actions 自动运行并提交。本地运行：

```sh
pip install pillow
BADGE_BASE_URL=https://cdn.jsdelivr.net/gh/zgdlifang/loon-rules@main/yingxia-badges/badges python3 generate.py
```
