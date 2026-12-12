# 泰拉档案馆 Android 典藏版

安卓端与电脑端共用上一级的 `terra/`。应用以系统 WebView 读取 APK 内的 `index.html` 和相对路径资源。安装要求 Android 7.0 或更高版本，建议使用更新过的 Android System WebView。阅读页不申请网络、存储等系统权限。资料出处由系统浏览器打开，需要联网。进度和书签只存于本应用，清除应用数据或卸载后会丢失。

## 重新打包

在 Windows x64 使用 Python 3.11 或更高版本，从项目根目录执行。当前设备保留了工具目录，通常只需最后一条命令。

```powershell
python android/prepare.py
python android/build.py --smoke
python android/build.py
```

1. `prepare.py` 从 Google 下载 Android SDK Platform 35 与 Build Tools 35.0.0，从 Amazon 下载 Corretto 17。所有工具校验 SHA-256 后放入 `android/kit/`，不修改系统设置。
2. `--smoke` 用小型测试页测试打包链。测试 APK 位于临时工作目录，不需要安装。
3. 正式构建生成 `泰拉档案馆-典藏版.apk`。脚本校验 APK 签名、对齐、启动项和权限，逐个核对 APK 资源与 `terra/` 的字节内容。

## 本地更新

`android/sign/` 中的个人签名密钥和密码由首次打包时随机生成。请一起妥善保留，切勿分享或提交到版本库。以后发布自用更新时保留包名、密钥及页面入口，增加 `AndroidManifest.xml` 中的 `versionCode`。在手机上覆盖安装可沿用本机进度。APK 本身不包含私钥或口令。

如果启用了页面返回逻辑，请让 `window.terraBack()` 在已处理时返回布尔值 `true`。其余情况下应用优先浏览器回退，到根页面则回到桌面。
