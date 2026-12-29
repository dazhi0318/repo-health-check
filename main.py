import argparse
import sys
from datetime import datetime, timezone
import requests

GITHUB_API = "https://api.github.com"


def get_repo_info(owner, repo):
    url = f"{GITHUB_API}/repos/{owner}/{repo}"
    resp = requests.get(url, timeout=15)
    if resp.status_code == 404:
        print(f"❌ 仓库不存在: {owner}/{repo}")
        sys.exit(1)
    resp.raise_for_status()
    return resp.json()


def get_readme(owner, repo):
    url = f"{GITHUB_API}/repos/{owner}/{repo}/readme"
    resp = requests.get(url, timeout=15)
    if resp.status_code == 404:
        return None
    resp.raise_for_status()
    return resp.json()


def get_commits(owner, repo, per_page=10):
    url = f"{GITHUB_API}/repos/{owner}/{repo}/commits"
    resp = requests.get(url, params={"per_page": per_page}, timeout=15)
    if resp.status_code != 200:
        return []
    return resp.json()


def check_file_exists(owner, repo, path):
    url = f"{GITHUB_API}/repos/{owner}/{repo}/contents/{path}"
    resp = requests.get(url, timeout=15)
    return resp.status_code == 200


def analyze(owner, repo):
    print(f"🔍 正在检查仓库: {owner}/{repo}\n")

    info = get_repo_info(owner, repo)
    readme = get_readme(owner, repo)
    commits = get_commits(owner, repo)
    has_license = info.get("license") is not None
    has_contributing = check_file_exists(owner, repo, "CONTRIBUTING.md") or check_file_exists(owner, repo, "CONTRIBUTING")
    has_security = check_file_exists(owner, repo, "SECURITY.md")

    score = 0
    suggestions = []

    if readme:
        score += 25
        size = readme.get("size", 0)
        if size > 500:
            score += 10
        else:
            suggestions.append("README 内容较短，建议补充项目介绍、安装和使用说明")
    else:
        suggestions.append("缺少 README，强烈建议添加")

    if has_license:
        score += 15
    else:
        suggestions.append("缺少 License，建议添加（如 MIT、Apache-2.0）")

    if commits:
        latest = commits[0].get("commit", {}).get("committer", {}).get("date")
        if latest:
            dt = datetime.fromisoformat(latest.replace("Z", "+00:00"))
            days = (datetime.now(timezone.utc) - dt).days
            if days <= 30:
                score += 20
            elif days <= 90:
                score += 10
                suggestions.append(f"最近一次提交距今 {days} 天，建议保持活跃")
            else:
                suggestions.append(f"仓库已 {days} 天未更新，活跃度较低")
    else:
        suggestions.append("无法获取提交记录")

    if has_contributing:
        score += 10
    else:
        suggestions.append("建议添加 CONTRIBUTING.md，方便其他开发者参与")

    if has_security:
        score += 10
    else:
        suggestions.append("建议添加 SECURITY.md，说明安全问题报告方式")

    if info.get("description"):
        score += 5
    if info.get("stargazers_count", 0) > 0:
        score += 5

    score = min(score, 100)

    print("=" * 50)
    print(f"仓库: {info.get('full_name')}")
    print(f"描述: {info.get('description') or '无'}")
    print(f"Stars: {info.get('stargazers_count', 0)} | Forks: {info.get('forks_count', 0)}")
    print(f"License: {info.get('license', {}).get('spdx_id') if info.get('license') else '无'}")
    print(f"默认分支: {info.get('default_branch')}")
    print("=" * 50)
    print(f"\n健康评分: {score}/100")
    print("\n检查结果:")
    print(f"  README: {'✅ 存在' if readme else '❌ 缺失'}")
    print(f"  License: {'✅ 存在' if has_license else '❌ 缺失'}")
    print(f"  CONTRIBUTING: {'✅ 存在' if has_contributing else '❌ 缺失'}")
    print(f"  SECURITY.md: {'✅ 存在' if has_security else '❌ 缺失'}")
    print(f"  最近提交: {'有记录' if commits else '无记录'}")

    if suggestions:
        print("\n改进建议:")
        for i, s in enumerate(suggestions, 1):
            print(f"  {i}. {s}")
    else:
        print("\n✅ 仓库整体状态良好！")

    print("\n" + "=" * 50)


def main():
    parser = argparse.ArgumentParser(description="GitHub 仓库健康检查工具")
    parser.add_argument("repo", help="仓库地址，格式: owner/repo")
    args = parser.parse_args()

    if "/" not in args.repo:
        print("❌ 格式错误，请使用 owner/repo 格式，例如: openai/openai-python")
        sys.exit(1)

    owner, repo = args.repo.split("/", 1)
    analyze(owner, repo)


if __name__ == "__main__":
    main()