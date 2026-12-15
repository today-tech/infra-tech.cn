# Infra Tech 官网

Infra Tech 是 TODAY Tech 旗下的基础技术线，网站提供框架、构建工具、IDE 工具和文档的统一入口。

## 本地预览

仓库没有运行时依赖：

```bash
python3 -m http.server 8000
```

访问 <http://localhost:8000/>。

## 页面

- `/` — Infra Tech 技术线首页
- [`today-infra.cn/`](https://today-infra.cn/) — TODAY Infrastructure 项目官网
- [`today-infra.cn/docs/`](https://today-infra.cn/docs/) — TODAY Infrastructure 官方文档
- [`/tools/maven-central-publishing/`](tools/maven-central-publishing/) — Gradle 发布插件、接入步骤与旧版迁移
- `/tools/today-infra-assistant/` — IntelliJ IDEA 开发辅助插件

## 部署

GitHub Pages 由 `.github/workflows/pages.yml` 发布，规范域名为 `https://infra-tech.cn/`。

Maven Central 发布工具页面打开时，通过 Shields.io 查询 Maven Central 上的 Gradle 插件标记工件版本。查询不到正式版时，安装示例保留 `<插件版本>` 占位符；页面提供 Maven Central 版本链接。

`/projects/today-infrastructure/` 跳转到 `https://today-infra.cn/`。项目首页和文档由 [`today-tech/today-infra.cn`](https://github.com/today-tech/today-infra.cn) 发布。
