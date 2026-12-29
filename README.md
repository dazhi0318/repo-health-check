# GitHub 仓库健康检查工具 (repo-health-check)

一个轻量级的 CLI 工具，帮助开源维护者快速评估 GitHub 仓库的健康状况。

## 功能

- 检查 README 是否存在及质量问题
- 检查是否有 License
- 检查最近提交活跃度情况
- 统计 Issue 与 PR 情况
- 检查是否有 CONTRIBUTING / SECURITY 等维护文档
- 生成清晰的健康报告

## 安装

```bash
git clone https://github.com/dazhi0318/repo-health-check.git
cd repo-health-check
pip install -r requirements.txt