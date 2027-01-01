# INFRA Tech 官网与文档中心

INFRA Tech 是 TODAY Tech 旗下的基础技术线。本站提供 Java 框架、开发工具、参考手册和 Java API 的统一入口。

## 本地预览

首页和工具页是静态 HTML，可在仓库根目录运行 `python3 -m http.server 8000` 预览。`docs/index.html` 是模板，完整的文档链接、版本号和索引需要先构建。

### 构建完整站点

准备 Python 3.10+、JDK 25、Node.js 24 和 npm，使用各项目自带的 Gradle Wrapper。将下列仓库按仓库名检出到同一个父目录，和本仓库并列：

| 项目 | 分支 | 文档源 | 本站路径 |
| --- | --- | --- | --- |
| TODAY INFRA Services | `master` | [infra-service-docs](https://github.com/today-tech/infra-services/tree/master/infra-service-docs) | `/docs/infra-services/` |
| INFRA Security | `main` | [infra-security-docs](https://github.com/today-tech/infra-security/tree/main/infra-security-docs) | `/docs/infra-security/` |
| INFRA LDAP | `main` | [modules/ROOT](https://github.com/today-tech/infra-ldap/tree/main/modules/ROOT) | `/docs/infra-ldap/` |

在本站仓库根目录运行：

```bash
python3 scripts/build-docs.py
python3 -m http.server 8000 --directory build/site
```

访问 <http://localhost:8000/docs/>。用 `--sources` 指定三个项目的父目录，`--site` 指定尚不存在的输出目录。再次构建时换一个输出目录或先移走上一次的产物。若依赖已缓存，可传入 `--offline --ui-bundle /绝对路径/ui-bundle.zip`，使用与各项目 Antora playbook 匹配的本地主题。

构建脚本从当前检出的 `gradle.properties` 读取开发版本，运行 `generateAntoraResources` 和聚合 Javadoc 任务，再使用各项目的 npm 依赖和 Antora playbook 渲染手册。构建会在项目检出中生成 Gradle 产物和 `node_modules/`。源码、手册正文和示例由各自的项目仓库维护。

每个项目的 `snapshot/reference/` 和 `snapshot/api/` 分别提供开发版手册和 Java API。项目根路径及 `snapshot/` 会跳到手册并保留查询参数和锚点。`/docs/versions.json` 记录构建时间、各项目版本、提交和入口。当前只发布开发版，尚无历史归档。

`python3 scripts/verify.py build/site` 可单独复查产物，检查版本、站点地图、品牌写法、所有 HTML 页面的站内文件链接以及 GitHub Pages 大小限制。

## 页面

- `/` — INFRA Tech 技术线首页
- [`/docs/`](docs/index.html) — 文档中心，按项目提供快速入门、参考手册和 Java API
- [`today-infra.cn/`](https://today-infra.cn/) — TODAY Infrastructure 项目官网
- [`today-infra.cn/docs/`](https://today-infra.cn/docs/) — TODAY Infrastructure 官方文档
- [`/tools/maven-central-publishing/`](tools/maven-central-publishing/) — Gradle 发布插件、接入步骤与旧版迁移
- `/tools/today-infra-assistant/` — IntelliJ IDEA 开发辅助插件

## 部署

在仓库 **Settings → Pages → Build and deployment** 中将 **Source** 设为 **GitHub Actions**，保留自定义域名 `infra-tech.cn`。直接从 `main` 根目录发布会跳过文档构建。

[Pages 工作流](.github/workflows/pages.yml) 在本站 `main` 更新、手动触发或每天北京时间 03:23 重新构建。验证通过后只上传组装好的站点，生成文件无需提交。规范域名为 `https://infra-tech.cn/`。

Maven Central 发布工具页面打开时，通过 Shields.io 查询 Maven Central 上的 Gradle 插件标记工件版本。查询不到正式版时，安装示例保留 `<插件版本>` 占位符；页面提供 Maven Central 版本链接。

`/projects/today-infrastructure/` 跳转到 `https://today-infra.cn/`。项目首页和文档由 [`today-tech/today-infra.cn`](https://github.com/today-tech/today-infra.cn) 发布。
