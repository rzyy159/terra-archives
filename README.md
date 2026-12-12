# 泰拉档案馆

个人离线阅读项目 · 典藏版 2.3.0 · 国服数据 80.2.0

按时间轴阅读《明日方舟》主线、活动、故事集和集成战略分支。支持逐句演出、小说阅读、剧情回顾、人物资料、密录、模组、补充档案和全文检索。包含后续剧情剧透。

## 安装包

登录拥有此私有仓库访问权限的账号，打开 [2.3.0 版本下载页](https://github.com/rzyy159/terra-archives/releases/tag/v2.3.0)。在 Assets 里按设备下载一个附件即可。

| 设备 | 附件 | 打开方式 |
| --- | --- | --- |
| Android 7 或更高版本 | [Android.apk](https://github.com/rzyy159/terra-archives/releases/download/v2.3.0/Terra-Archives-2.3.0-Android.apk) | 直接安装。已有旧版时请覆盖安装，勿先卸载 |
| 电脑 | [Windows.zip](https://github.com/rzyy159/terra-archives/releases/download/v2.3.0/Terra-Archives-2.3.0-Windows.zip) | 完整解压后双击「打开时间轴.html」 |

两个附件与[本地校验表](典藏版-SHA256.txt)中同扩展名的文件内容一致，下载名改为英文。页面上另有 GitHub 自动生成的源码压缩包。

## 在电脑上打开

完整克隆仓库，或在 GitHub 选择 **Code → Download ZIP** 并解压。双击 [打开时间轴.html](打开时间轴.html) 或 [terra/index.html](terra/index.html)。可使用 Edge 或 Chrome 打开本地文件，无需启动服务器。GitHub 的文件预览只显示源码。

阅读进度、收藏和书签保存在设备本地。建议使用固定的浏览器及目录。换设备、换路径或清除浏览器数据都可能影响存档。

- [典藏版使用说明](典藏版使用说明.txt) · [验收记录](典藏版验收记录.md) · [脚本核对表](典藏版脚本核对表.csv)
- [逐篇验收清单](逐篇验收清单.html) · [人物关系速查](人物关系速查.html) · [立绘校准报告](立绘校准报告.html)

## 目录

| 位置 | 内容 |
| --- | --- |
| `terra/` | 当前完整网页与离线资源，Android 也从这里打包 |
| `src/` | 时间轴模板、篇章元数据和早期生成脚本 |
| `tools/` | 数据整理、回顾原稿、人物小传、生成脚本、测试及桌面打包 |
| `android/` | Android WebView 阅读器源码与构建脚本 |
| `cache/cn/`、`cache/stages/` | 构建所需的国服数据快照与分节数据 |
| `cache/` 中的已跟踪表 | 人物、立绘、剧情和统计索引。不要整体清空这个目录 |
| `babel/`、`people_work/`、`recap_work/` | 巴别塔早期样板与资料处理脚本 |

## 本地构建

在 Windows 上从仓库根目录运行。可直接用已有的 `terra/` 打包。重新下载原始媒体和生成剧情数据并非打包的前置步骤。

```powershell
python tools/package_pc.py
python android/prepare.py
python android/build.py
python tools/check_release.py
```

Android 工具链首次准备需要联网。参见 [Android 构建说明](android/README.md)。私钥和签名口令只保留在原设备，另请妥善离线备份整个 `android/sign/`。换机后若要覆盖安装原应用，应先安全恢复原签名资料。新生成的签名无法覆盖原版。APK 与桌面 ZIP 作为 Release 附件单独保存，历史验收文档中的相对路径指向本地构建产物。

## 维护与检查

阅读或打包现成网页不需要安装以下 Python 库。维护数据或运行浏览器检查时，可在独立虚拟环境中安装 [requirements.txt](requirements.txt)，并使用本机 Edge。

```powershell
python -m pip install -r requirements.txt
python tools/coverage.py
python tools/acceptance.py
python tools/check_catalogue.py
python tools/all_ui.py
```

调整人物或回顾后，可依次运行 `tools/profiles.py`、`tools/enrich.py`、`tools/retell.py`、`tools/report.py`、`tools/catalogue.py`。生成脚本会改写对应文件，运行后查看 Git 差异。部分早期取材脚本需要外部来源或原始缓存，仓库未附完整下载缓存和旧版解压目录。

## 资料来源

[PRTS 剧情一览](https://prts.wiki/w/剧情一览) · [PRTS 剧情角色一览](https://prts.wiki/w/剧情角色一览) · [国服游戏数据](https://github.com/Kengxxiao/ArknightsGameData)

本仓库供个人回顾与维护。原作剧情、美术、音频等素材权利归各自权利人所有。请保持仓库私有。
