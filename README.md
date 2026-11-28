# Infra Tech 官网

Infra Tech 是 TODAY Tech 旗下的基础技术线，网站用于展示框架、构建工具、IDE 工具和统一入口。

## 本地预览

仓库没有运行时依赖：

```bash
python3 -m http.server 8000
```

访问 <http://localhost:8000/>。

## 页面

- `/` — Infra Tech 技术线首页
- `/projects/today-infrastructure/` — TODAY Infrastructure 框架页
- `/tools/maven-central-publishing/` — Maven Central 发布工具
- `/tools/today-infra-assistant/` — IntelliJ IDEA 开发辅助插件

## 部署

GitHub Pages 由 `.github/workflows/pages.yml` 发布，规范域名为 `https://infra-tech.cn/`。

`today-infra.cn` 作为框架短域名入口，后续跳转到本仓库的 TODAY Infrastructure 项目页，不单独维护第二套网站。
