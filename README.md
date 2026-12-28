# MindTab Folder Bridge · v1.0.0

离线生成适用于 MindTab 0.3.1 空库的书签导入副本，保留顶层目录、子目录和未分类链接。独立工具，无需安装依赖。原始问题见 [MindTab #15](https://github.com/Zhiheng-07/mindtab/issues/15)。

An unofficial offline converter for [MindTab 0.3.1](https://github.com/Zhiheng-07/mindtab/releases/tag/v0.3.1). Its importer skips every top-level folder. This tool places your folders under one marked toolbar, unwrapping only existing top-level toolbars explicitly marked PERSONAL_TOOLBAR_FOLDER="true". Ordinary folders named “Bookmarks bar” stay intact.

## 使用 / Usage

解压后在目录中打开终端。使用 Python 3.10+，仅依赖标准库。先运行示例，再把 example.html 换成自己的原始备份，输出请用新文件名。

Extract the ZIP and run in that directory with Python 3.10+ (standard library only). Replace example.html with your UTF-8 backup and pick an unused output name.

~~~sh
python folder_bridge.py example.html import.html
~~~

在空的 MindTab 库中选择「设置 → 数据管理 → 导入书签 HTML」，选择 import.html。核对 First 在 Alpha，Second 在 Beta/Sub，Loose 未分类。保留原件，导入已有库可能改变已有链接的归属。

In a fresh MindTab library, open Settings → Data management → Import bookmarks HTML and select import.html. Expect First in Alpha, Second in Beta/Sub and Loose at root. Keep the original. Importing into an existing library may reassign URLs. If a future importer preserves ordinary top-level folders, test the original first.

## 限制 / Limits

- 支持 MindTab 和 Chromium 风格的 UTF-8 Netscape HTML。仅保留 HTTP(S) 链接、标题、目录与有效数字 ADD_DATE。图标、标签和其他属性不保留。目录名和标题会去除首尾空白。空目录不会在 MindTab 中恢复，同级同名目录可能合并。
- Use UTF-8 MindTab or Chromium-style Netscape HTML. Keeps HTTP(S) links, trimmed names and titles, and numeric ADD_DATE values. Icons, tags and other attributes are dropped. MindTab can merge same-name siblings and skips empty folders.
- 遇到相同网址、超过 2,000 条、非网页链接或不支持的结构会报错。只处理本地文件，不联网，不覆盖。输出仍含私人网址，请妥善保管。删除解压目录即可卸载。
- Exact duplicate URLs, over 2,000 entries, unsupported links or unsupported structures can stop conversion. No network or overwrites. Keep the output private. Delete the extracted files to uninstall.

## 验证 / Verification

~~~sh
python -m unittest -v
~~~

v1.0.0 首次发布。6 组测试覆盖转换、混合目录、异常、数量上限、转义和文件保护。另在隔离 Edge 配置加载 MindTab v0.3.1 官方 ZIP，用上述模拟数据实际导出，再分别直接导入和转换后导入空库，核对 IndexedDB。另测 Chromium 公开样本。未使用个人书签。

First release. Six offline tests. For an independent round trip, import the example copy into MindTab 0.3.1, export from the extension, convert that export and import into a fresh profile. Direct import loses Alpha and Beta. Conversion preserves both. Also tested the [Chromium mixed sample](https://github.com/chromium/chromium/blob/main/chrome/test/data/bookmark_html_writer/bookmarks_in_other.html) with expected paths F1, F1/F2 and root. Third-party software and fixtures are not bundled. MIT license.
