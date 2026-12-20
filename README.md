# publish-to-gh-action

将 rogsoft 插件仓库中 `build.py` 生成的同名插件包（`<插件名>.tar.gz`）发布到 GitHub Release 的 GitHub Action。

[![license](https://img.shields.io/github/license/worm-holes/publish-to-gh-action.svg)](./LICENSE)

## 功能

- 删除同版本已存在的 release 与 tag（支持幂等重复发布）
- 以 draft 方式创建 release 并上传插件包，tag 默认创建在 main 分支
- 计算插件包的 MD5 并写入 release body
- 发布 release，确认可见后自动清理残留的 draft
- 插件包名自动从仓库名推导（取最后一个 `_` 段并转小写），也可手动指定

## 使用

在**插件仓库**中添加 `.github/workflows/release.yml`：

```yaml
name: Release

on:
  push:
    branches:
      - main   # 推送到 main 分支时触发

permissions:
  contents: write

jobs:
  release:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v5

      - name: Build plugin package
        run: python build.py   # 插件仓库中的构建脚本，生成 <插件名>.tar.gz

      - name: Get plugin version
        id: version
        run: echo "version=$(cat version)" >> "$GITHUB_OUTPUT"   # 读取仓库根目录的 version 文件

      - name: Publish to GitHub Release
        uses: worm-holes/publish-to-gh-action@main
        with:
          version: ${{ steps.version.outputs.version }}   # 必填：纯版本号，如 1.2.3
          token: ${{ secrets.GH_TOKEN }}                  # 必填：GitHub 令牌
          # name: 插件名        # 可选，默认取仓库名最后一个 "_" 段（小写）
          # prerelease: "true" # 可选，标记为预发布
```

## 输入

| 输入         | 必填 | 默认值                        | 说明                                                                                                                 |
| ------------ | ---- | ----------------------------- | -------------------------------------------------------------------------------------------------------------------- |
| `version`    | 是   | -                             | 发布版本；tag 使用纯版本号（如 `1.2.3`），release title 使用带 `v` 的版本号（如 `v1.2.3`）；tag 默认创建在 main 分支 |
| `token`      | 是   | -                             | GitHub 令牌，需要 `contents: write` 权限（`secrets.GH_TOKEN`）                                                       |
| `name`       | 否   | 仓库名最后一个 `_` 段（小写） | 插件包名（不含 `.tar.gz` 后缀）                                                                                      |
| `prerelease` | 否   | `false`                       | 设为 `"true"` 时标记为预发布                                                                                         |

## 权限

工作流需要声明 `permissions: contents: write`。`token` 填写仓库 Secrets 中的 `GH_TOKEN` 即可，可完成创建/更新 release、上传资产；令牌建议使用具有 `repo` 权限的个人访问令牌，以便删除旧 tag（例如由其他账号推送的 tag）时也有足够权限：

```yaml
with:
  token: ${{ secrets.GH_TOKEN }}
```

## 工作流程

1. 检查同版本 tag，若存在则删除对应 release 和 tag
2. 以 draft 形式创建 release，tag 默认创建在 main 分支
3. 上传 `<插件名>.tar.gz` 并计算 MD5
4. 将 MD5 写入 body 并发布 release
5. 轮询确认 release 可见后，清理所有残留的 draft release

## 本地运行

```bash
pip install -r requirements.txt
python release.py --ver 1.0.0 --token <令牌> [--name 插件名] [--prerelease true]
# 令牌也可通过 GH_TOKEN 环境变量传入
```

## License

[Apache License 2.0](LICENSE)
