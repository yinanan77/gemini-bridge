# 手机验证 Gemini 4 Neon High

此分支只检查一件事，即指定的 GitHub Codespace 能否通过 Google 个人登录拿到 `gemini-4-neon-high` 的新回复。验证成功后仍需单独接通任务触发、结果回传和附件。脚本不会上传素材，也不会把登录信息写入仓库。

## 在 iPhone 上使用已有的 Codespace

1. 用自己信任的、支持 GitHub Codespaces 的手机终端直接连接已有工作区，选择 `mobile-neon-setup` 分支对应的 Codespace。无需新建机器。第三方终端可能需要额外的 GitHub 授权，请先核对发布者和访问范围。如果不希望给其他应用授权，可用下文的 GitHub CLI 方式。
2. 新开一个终端，执行下方命令。若不在预期的分支，命令会停下。请先核对工作区。

   ```sh
   cd /workspaces/gemini-bridge && test "$(git branch --show-current)" = mobile-neon-setup && bash bridge/mobile-setup.sh
   ```

3. 若显示 `AUTH_REQUIRED`，打开这次命令生成的 Google 链接并用自己的个人账号确认。回到手机终端的 `Paste the authorization code` 提示，粘贴这次的授权码并回车。只在此提示中粘贴，切勿发送到聊天框、普通 Shell 命令行或 GitHub。脚本随后会自动验收。
4. 若出现 `AUTH_OK`，等待本次模型测试结果。手机端的兼容性需在实际设备上验证。

## 从一台安卓手机独立登录

在同一部手机的终端和浏览器里完成登录，授权码只交给 Google 官方 `agy`。不依赖远程桌面或跨设备剪贴板。需要可用的 GitHub Codespace、个人 Google 账号和所选模型的权限。Codespace 使用会消耗账户配额，闲置后会停机。

1. 在自己的 [Termux](https://termux.dev/) 里运行以下命令。已装好并已授权 GitHub CLI 的用户可跳过安装和登录。有多个 GitHub 账号时先用 `gh auth status` 确认当前账号。

   ```sh
   pkg install gh openssh
   gh auth login --hostname github.com --web --git-protocol https --scopes codespace
   ```

   在 GitHub 官方页面完成设备授权。如果已登录但提示缺少 codespace 权限，用 `gh auth refresh -h github.com -s codespace`。仅在自己的手机上授权。

2. 连接你已有的 Codespace，选择检出 `mobile-neon-setup` 分支的那个。首次连接时 GitHub CLI 可能会在手机上建立 SSH 密钥。仓库副本请自行替换仓库名。

   ```sh
   gh codespace ssh -R yinanan77/gemini-bridge
   ```

3. 在远端终端运行以下命令。若分支不对或文件缺失，先核实工作区，避免覆盖未提交的改动。

   ```sh
   cd /workspaces/gemini-bridge && git branch --show-current
   bash bridge/mobile-setup.sh
   ```

4. 已登录时自动进入模型测试。出现 `AUTH_REQUIRED` 时，在手机上打开本次终端给出的 Google 授权链接，用自己的个人账号确认。复制本次页面生成的授权码，回到同一手机的 Termux，确认终端仍停在 `Paste the authorization code` 提示，长按粘贴并回车。脚本会自动复查登录并验证模型。若已返回普通的 `$` 命令提示符，请勿粘贴。授权码和回调地址均不要发给任何人、写入文件或发布到 GitHub。

## 只检查，不重新登录

```sh
bash bridge/mobile-setup.sh --status
bash bridge/mobile-setup.sh --verify
```

第一条只查本机登录，无模型调用。第二条仅在已登录时发一次随机字符串测试，会消耗模型额度。两者都不会发起登录。脚本使用 [Antigravity CLI 1.5.28 或更新版本](https://github.com/google-antigravity/antigravity-cli/releases) 提供的登录命令。检测到不支持的旧版本时请先运行 `agy update`。

| 结果 | 含义 |
| --- | --- |
| `AUTH_REQUIRED` | 本机缺少登录态。只检查时退出码为 10，模型未被调用。 |
| `AUTH_OK` | CLI 检测到登录态。还需核对账号、模型权限和实际响应。 |
| `"status": "verified"` | 本次调用返回指定模型、匹配的会话 ID、成功状态和正确的随机字符串。 |
| 退出码 11 至 16 | CLI 不可用、环境不符、登录状态未知、无交互终端、登录中断或返回后仍未登录。 |
| `Receipt mismatch` 或超时 | 没有得到符合要求的回执，不能当作已完成。 |

请保留同一个执行环境。普通 GitHub Actions 托管任务在其他机器上运行，不能直接复用本机登录。不要把 Codespace 的配置目录或登录令牌复制到仓库、日志、缓存或构建产物。

参考 [GitHub CLI 的 Codespaces SSH 命令](https://cli.github.com/manual/gh_codespace_ssh) 和 [Google 的个人登录、远程授权说明](https://antigravity.google/docs/install/)。
