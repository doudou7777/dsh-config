# DSH 配置记录（用于另一台电脑复刻）

采集自本机 Windows 上的 DeepSeek Harness（DSH）。首次采集 2026-10-31，本次刷新 **2026-11-01**（技能条目 58 → 40）。
目标：把这台机器上已经调好的 DSH 环境（模型路由、权限、插件、预设、技能、桌宠、密钥）在新电脑上原样重建。

---

## 1. 源机器环境版本（新机器需对齐）

| 项 | 值 |
| --- | --- |
| OS | Windows 11（build 26200，用户 `51509`） |
| Node | v24.18.0 |
| npm | 11.16.0 |
| pnpm | 11.22.0 |
| dsh CLI | `@deepseek-ai/dsh` 0.2.1-rc.5（全局 npm 安装） |
| CLI 安装目录 | `C:\Users\51509\AppData\Roaming\npm\node_modules\@deepseek-ai\dsh\` |
| `dsh` 命令入口 | `C:\Users\51509\AppData\Roaming\npm\dsh.cmd` |
| DSH_HOME | `C:\Users\51509\.dsh` |
| 使用的 profile | `web`（即 `dsh web`） |
| Web GUI | http://127.0.0.1:8088 |

DSH 的 profile 是一叠插件 bundle 的补丁层：`~/.dsh/profiles/web/cordis.yml` 是空的根，
真正的配置来自 `package.json` 的 `dsh.profile.bundles` 顺序 + 用户层 `cordis.patch.yml`。
改配置一律改 `cordis.patch.yml`，不要改 `package.json` 或根 `cordis.yml`。

---

## 2. 备份包里有什么

```
dsh-config-backup\
  README.md                    ← 本文件
  restore.ps1                  ← 一键还原脚本（新机器上执行）
  MANIFEST.json                ← 文件清单 + 每个文件的 sha256（除自身外全覆盖）+ counts + 排除清单
  files\dsh-composed-config.yml ← `dsh --profile web --dump-config` 的完整合成结果（1439 行，2026-11-07 重新 dump，最权威的现状快照）
  files\.dsh\...                ← 需要放回 %USERPROFILE%\.dsh 的配置（不含 node_modules / 会话数据 / .dsh-memory / skins）
  files\.agents\skills\...      ← 40 个技能真目录（放回 %USERPROFILE%\.agents\skills）
  files\.claude\skills\...      ← 0 个真目录：4 个 symlink 不入库，由 restore.ps1 重建 Junction
  secrets\credentials.example.yaml ← 凭据模板（本仓库不含任何真实密钥，__FILL_ME__ 需自行填）
```

---

## 3. 核心配置逐项（全部位于 `~/.dsh/profiles/web/cordis.patch.yml`）

| 行 | entry id | 配置 | 值 |
| --- | --- | --- | --- |
| 15-20 | `webserver` | host / port | `127.0.0.1` / `8088`（避开 winnat 保留段；`dsh web --port/--host` 仍可覆盖） |
| 27-31 | `furongjun1999-dsh-memory` | 记忆体插件上游 key | `env.DEEPSEEK_API_KEY = '__FILL_ME__'`（原值不入库，见 §8） |
| 31-38 | `web-ui-pet` | 桌宠 | `whale-girl-refined`，visible，size 160，right 85，bottom 148 |
| 39-42 | `ui-settings-general` | 欢迎公告版本 | `2026-09-28.1` |
| 43-56 | `permission` | 权限预设 | read-only / workspace-write / danger-full-access 三档，`defaultPreset: danger-full-access` |
| 57-62 | `agent-default-model` | 默认模型路由 | `provider: deepseek-official`，`model: deepseek-flash`，`reasoningEffort: max` |
| 63-66 | `ui-theme` | 主题 | `dark` |
| 70-75 | `desktop-launcher` | 桌面启动器 | `enabled: true`，`dshCommand: C:\Users\51509\AppData\Roaming\npm\dsh.cmd`，`url: http://127.0.0.1:8088` |
| 83-84 | `web-ui-skill-explorer` | 技能浏览器 | `disabled: false`（web-all 默认关，用户层打开） |
| 85-88 | `web-ui-usage` | 用量面板 | `enabled: false` |

注意两个易踩的坑（都写在这个文件的注释里，迁移时别丢）：
1. `furongjun1999-dsh-memory` 的 entry id 带命名空间前缀；写成旧的 `dsh-memory` 会“entry not found”并静默丢弃整段 config。
2. `desktop-launcher` 必须显式写 `enabled`/`url`，否则走 schema 默认（enabled=false、端口 3080）→ 路由不注册。

---

## 4. 插件与依赖（`~/.dsh/profiles/web/package.json`）

20 个依赖、22 个 bundle，加载顺序即 `dsh.profile.bundles` 数组顺序：

```
@deepseek-ai/dsh-base
@deepseek-ai/dsh-web-app
dshmarket ^1.73.7
@linxin666/dsh-web-all 0.4.13
@anionex/dsh-vision-toolkit ^0.1.48
dsh-cost-meter ^1.9.46
gongwen-skill ^2.15.0
dsh-better-sidebar ^0.28.2
@linxin666/dsh-desktop-launcher 0.3.13
@furongjun1999/dsh-memory 0.9.21
billion-context 0.1.212
@linxin666/dsh-client-ui-skill-explorer 0.4.13
@michengai/dsh-skills-manager 1.2.25
dsh-wsl-tool 2.2.4
@wxg-prc-cpg/browser-skill-dsh-plugin 0.4.0
@liustack/modlens 3.27.2
dsh-skill-hub 0.3.30
@nanmicoder/dsh-agent-teams 0.1.28
dsh-image-gen 0.10.0
dsh-plugin-wallpaper-engine 1.4.0
@anysearch/anysearch-dsh ^0.1.8
@agents-anywhere/dsh-bridge-next 2.1.0
```

`pnpm-workspace.yaml` 的三个关键点：`nodeLinker: hoisted`、`autoInstallPeers: false`、
`minimumReleaseAgeExclude`（松绑新版本冷却，否则依赖装不上）、以及 `patchedDependencies` 指向 `patches/` 下 2 个本地补丁：

- `patches/@linxin666__dsh-desktop-launcher@0.3.13.patch`
- `patches/gongwen-skill@2.15.0.patch`

这两个补丁是**本地改的**，npm 上没有，必须随包复制，否则行为不一致。
`compatibility.json` 里有一条兼容性豁免：`@anionex/dsh-vision-toolkit@0.1.48` 允许跑在 `0.2.1-rc.5`。

### 4.1 2026-11-07 新增的两个插件

| 包 | 作用 | 启用与运行要点 |
| --- | --- | --- |
| `@anysearch/anysearch-dsh ^0.1.8` | 联网检索：`anysearch_search`、`anysearch_batch_search`、`anysearch_capabilities`，并接管 `web_search` / `web_fetch` 的 provider | 装后当场热挂载，**无需预配 API Key**（官方每天 1000 次免费额度） |
| `@agents-anywhere/dsh-bridge-next 2.1.0` | Agent Anywhere 手机/其他设备远程控制 | 插件页开关**默认关**；打开后写进的是 `package.json`（不是 `cordis.patch.yml`），**必须真重启** `dsh web` 侧栏才会长出「远程控制」 |

AA 的 peer 本机全部满足：`@deepseek-ai/cordis` 4.0.5（需 ~4.0.4）、`dsh-typert-protocol` 0.2.1-rc.5（需 >=0.2.0-rc.1 <0.3.0-0）、schemastery 3.18.5。
启动后侧栏会同时有两个入口：本机原有的 `dsh-remote-bridge`「配对手机（协议 v1）」与 AA 的「远程控制」，两者互不替代。

---

## 5. Agent 预设（`~/.dsh/.agent-presets/`，24 个）

build-error-resolver, code-explorer, code-reviewer, code-simplifier, comment-analyzer,
conversation-analyzer, gongwen-skill, harness-optimizer, kaggle-miner, liangshen,
literature-reviewer, loop-operator, paper-miner, performance-optimizer, planner,
pr-test-analyzer, python-reviewer, pytorch-build-resolver, rebuttal-writer, refactor-cleaner,
scholar, security-reviewer, silent-failure-hunter, tdd-guide

每个目录是 `preset.yml` + `agent.cordis.yml`；`liangshen` 额外带 `custom-bash.mjs`、`tool-bootstrap.mjs`、`NOTICE`，
这三个文件一起复制，缺了自定义 shell 工具就起不来。

---

## 6. 技能（两个根目录都会被加载）

- `%USERPROFILE%\.agents\skills` —— **40 个真目录**，技能本体都在这里
- `%USERPROFILE%\.claude\skills` —— 4 项，全部是指向 `.agents\skills` 同名目录的 **Windows symlink**
  （experiment-data-tidy / find-skills / gongwen-skill / maintaining-windows-health）；**0 个真目录**
  （2026-11-01 删除了孤儿目录 `实验数据整理`，那是 2026-08-21 之前的旧版遗留）

⚠️ 移植陷阱：那 4 个 symlink 的目标是绝对路径 `C:\Users\51509\.agents\skills\...`，拷到新机器（用户名不同）就是死链。
所以备份包里**没有**保留这 4 个链接，`restore.ps1` 第 3 步会用 Junction（`New-Item -ItemType Junction`，不需要管理员/开发者模式）
按本机路径重建。手工还原时也要这么做，别直接复制链接本身。

技能开关与分组状态在 `~/.dsh/dsh-skill-hub.json`（version 4，`disabled: []`，一个默认分组「通用」）。

## 7. 皮肤 / 桌宠 / 市场

- 皮肤：**自 2026-11-01 起整目录不备份**（`~/.dsh/skins/` 已从仓库移除）。生效项仍记录在 `~/.dsh/skin-center-active.json`
  （源机器当前是 `catppuccin`），新机器需在市场里重新安装皮肤
- 壁纸目录 `~/.dsh/skin-center/wallpapers` 未备份（个人图片，按需单独拷）
- 桌宠状态：`~/.dsh/pet.json`（petId `whale-girl-refined`，昵称「小马小马」，亲密度数据一并保留）
- 市场：`~/profiles/web/.dsh-market/state.json` → `region: china`、自动选区域

---

## 8. 凭据（本仓库不含任何密钥）

本仓库**已彻底去掉明文凭据**：所有 API key 与配对 secret 都替换成占位符，真实值只留在这台机器的 `~/.dsh/` 下。
占位符约定：YAML/JSON 字段值 `__FILL_ME__`，示例文件里也是 `__FILL_ME__`。

新机器上三处要自己填（都不在仓库里）：

| 文件 | 怎么来 | 填什么 |
| --- | --- | --- |
| `~/.dsh/.credentials.yaml` | 拿 `secrets/credentials.example.yaml` 复制改名（restore.ps1 会自动放一份） | `refs.DEEPSEEK_API_KEY`、`records.client-connection/browser-session.payload.secret` |
| `~/.dsh/profiles/web/cordis.patch.yml:30` | 已在仓库里（值被抹掉） | 同一个 DeepSeek key，记忆体插件的 python 子进程要用 |
| `~/.dsh/remote-web-ui-registry/web.json`、`desktop.json` | 已在仓库里（id/secret 被抹掉） | 手机/局域网接入的配对 secret；不用就删掉整个文件让 DSH 重新生成 |

环境背景（价值在“配了哪些、没配哪些”）：
- `deepseek-official` 是唯一配了凭据的 provider（`credential: env`，读 `DEEPSEEK_API_KEY`）；其余 10 个（kimi-coding / minimax / minimax-cn / moonshotai / moonshotai-cn / openai-codex / opencode-go / openrouter / zai / zai-coding-cn）都是 `credential: none`，即未配置。
- 图像生成默认走 google `gemini-3.1-flash-image`，本机磁盘上没有找到对应的 key 持久化文件（只在运行时设置里），换机器需要在设置卡里重新填。
- 填好后校验：设置页能看到 DeepSeek 余额；记忆体插件（灵枢）不再报鉴权失败。

## 9. 新机器还原步骤

前置：Windows，Node 24.x，pnpm 11.x。`pnpm` 缺失时：`npm i -g pnpm@11.22.0`。

```powershell
# 0) 装 dsh（版本对齐，别装 latest）
npm i -g @deepseek-ai/dsh@0.2.1-rc.5
dsh --version   # 期望 0.2.1-rc.5

# 1) 一键还原（脚本在备份包根目录）
cd <备份包目录>
powershell -ExecutionPolicy Bypass -File .\restore.ps1

# 2) 脚本最后会提示手动确认的项，改完再启动
dsh web
# 浏览器打开 http://127.0.0.1:8088
```

restore.ps1 做的事（可按需手工逐条执行）：
1. 校验 `dsh`、`pnpm` 存在；
2. `files\.dsh\*` 复制进 `%USERPROFILE%\.dsh\`（已存在的 `cordis.patch.yml` / `package.json` 会先存成 `.bak-<时间戳>`）；
3. `files\.agents\skills` 复制回家目录；`files\.claude\skills` 只在包内存在时才复制（当前包里没有该目录），
   再为 4 个 .claude 技能建 Junction（源目录缺失就跳过，不报错）；
4. 检查 `%USERPROFILE%\.dsh\.credentials.yaml`：仓库里只有模板 `secrets\credentials.example.yaml`，脚本在文件缺失时会放一份模板过去，**`__FILL_ME__` 必须手工替换**；
5. 把 `desktop-launcher.dshCommand` 改成本机 `(Get-Command dsh).Source`；
6. `cd ~\.dsh\profiles\web; pnpm install`（`patchedDependencies` 会自动打上两个本地补丁）。

⚠️ pnpm 11 的 store 路径与旧版不同：目标机 `node_modules` 若是旧 store 链接出来的，`pnpm install` 会报 `ERR_PNPM_UNEXPECTED_STORE`，
加 `--store-dir "$env:LOCALAPPDATA\pnpm\store"` 重跑即可。AA 插件带进来的 `@dataiku/uv@0.12.0` 需要放行 postinstall，
`pnpm-workspace.yaml` 里已写好 `allowBuilds: { '@dataiku/uv': true }`；删掉会报 `ERR_PNPM_IGNORED_BUILDS`，`uv.exe` 不落地。

---

## 10. 新机器上必须手工改的项（机器相关）

| 位置 | 现值（源机器） | 新机器改成 |
| --- | --- | --- |
| `cordis.patch.yml:74` | `dshCommand: C:\Users\51509\AppData\Roaming\npm\dsh.cmd` | 本机 `(Get-Command dsh).Source` |
| `~/.dsh/storages/workspace.json` | **已从仓库删除**（原文件含 10 个工作区的本机路径与一条含真实姓名的标题） | 不用管：新机器启动后按自己打开的目录自动重建 |
| `cordis.patch.yml:20` | `port: 8088` | 若 8088 被占，改这里或启动时 `dsh web --port <n>` |
| `remote-web-ui-registry/web.json` | id/secret 已抹成占位符 | 想手机连就填自己的一对；只想本机用可删掉整个文件，DSH 会重新生成 |

不需要改的：模型路由、权限预设、主题、桌宠、插件顺序、补丁、预设、技能。

---

## 11. 验收清单（新机器启动后逐条核）

- [ ] `dsh --version` = 0.2.1-rc.5；`dsh web` 起得来，端口 8088，绑定 127.0.0.1
- [ ] 插件管理器里 22 个 bundle 全部 loaded，无 `entry not found` 报错
- [ ] AnySearch 可用：调 `anysearch_capabilities()` 应返回 academic / code / finance … 等域列表（无需 Key）
- [ ] 侧栏同时有「配对手机（协议 v1）」与「远程控制」两个入口（后者要求 AA 在 `dsh.profile.bundles` 里且真重启过）
- [ ] 模型默认 `deepseek-official / deepseek-flash`，reasoning effort = max
- [ ] 权限默认 `danger-full-access`（沙箱 danger-full-access + approval never）
- [ ] 主题 dark，桌宠「小马小马」在右下；皮肤需在市场重装（`skins/` 未备份）
- [ ] 技能列表：`.agents` 40 个 + `.claude` 4 个 Junction，技能浏览器（skill-explorer）可用
- [ ] Agent 预设 24 个可见，`liangshen` 的自定义 bash 工具能起
- [ ] 用量面板仍为关闭（`web-ui-usage.enabled: false`）
- [ ] DeepSeek 余额能刷出来（说明 `__FILL_ME__` 已换成真实 key）

---

## 12. 故意没备份的东西（以及原因）

| 路径 | 原因 |
| --- | --- |
| `~/.dsh/profiles/web/node_modules` | 数万文件；用 `pnpm install` 从 lockfile 重建即可 |
| `~/.dsh/sessions`、`attachments`、`dsh-session-archive`、`cache` | 会话历史与附件，属于个人数据，不是配置 |
| `~/.dsh/logs`、`*.log`（web.log 等） | 运行日志 |
| `~/.dsh/storages/cost-meter`（ledger.json 384 KB） | 用量账本，属于历史账单 |
| `~/.dsh/.dsh-memory/`（整目录） | 认知图记忆与睡眠事件，属于内容；**2026-11-01 起整目录不备份**（旧版只保了 `data/policy.json`） |
| `~/.dsh/skins/`（整目录） | 皮肤文件；**2026-11-01 起整目录不备份**（旧版曾收录 `skins/catppuccin/` 的 8 个文件） |
| `~/.dsh/skin-center/wallpapers` | 个人壁纸图片 |
| `~/.dsh/task-board`、`dsh-agents/ledger.json` | 任务板与团队运行记录（ledger 为空） |
| `~/.dsh/storages/workspace.json` | 工作区索引含本机路径与真实姓名，**已从仓库删除**（新机器自动重建） |
| `~/.dsh/remote-bridge/devices.json` | 已配对设备公钥与 token 哈希（本机 4 台）；换机器重新扫码配对即可 |
| `~/.dsh/remote-web-ui-relay-bridge.json` | relay 桥接运行态（instance id / endpoint / 上游端口），插件自行重建 |

想连记忆一起搬：额外拷 `~/.dsh/.dsh-memory/data/mdcg`（先确认体积）。
想连皮肤一起搬：额外拷 `~/.dsh/skins/<皮肤名>` 整个目录到新机器的同路径。

---

## 13. 回滚 / 排错

- 起不来先看 `dsh --profile web --dump-config` 是否报错（配置层冲突会在这里现形），再比对包里的 `files/dsh-composed-config.yml`。
- 报 `entry not found` → 某个 patch 的 entry id 与插件实际 id 不一致（典型：dsh-memory 的命名空间前缀）。
- `listen EACCES` → 端口落在 Windows 保留段，换端口。
- 补丁没生效 → 确认 `pnpm-workspace.yaml` 里有 `patchedDependencies`，并且 `pnpm install` 真的跑过（`node_modules/@linxin666/dsh-desktop-launcher` 内容应与 npm 原版有差异）。
- **改了插件却“重启没反应”** → 先确认旧进程真的死了：`Get-NetTCPConnection -State Listen -LocalPort 8088 | Select OwningProcess`，再 `Get-Process -Id <pid> | Select StartTime`。启动时间早于这次改动，就是新实例被端口顶掉、旧进程还在服务旧配置。
- **桌面快捷方式不会重启** → `@linxin666/dsh-desktop-launcher` 的 `launcher.ps1` 只要探到 8088 已通（含 401）就只 `Start-Process` 打开浏览器，不杀旧进程。换配置必须自己 kill + 重启。
- `ERR_PNPM_UNEXPECTED_STORE` → pnpm 11 换了默认 store，加 `--store-dir "$env:LOCALAPPDATA\pnpm\store"`。
- `ERR_PNPM_IGNORED_BUILDS: @dataiku/uv` → `pnpm-workspace.yaml` 的 `allowBuilds` 里写 `'@dataiku/uv': true`。

---

## 14. 本仓库的脱敏检查记录

上传前做过的处理与验证（可复现）：

| 处理 | 对象 | 结果 |
| --- | --- | --- |
| 删除真实凭据文件 | `secrets/.credentials.yaml` | 移除，替换为 `secrets/credentials.example.yaml`（结构保留，值改 `__FILL_ME__`） |
| 抹掉 API key | `files/.dsh/profiles/web/cordis.patch.yml:30`、`files/dsh-composed-config.yml` | 改为 `'__FILL_ME__'`，并保留一行填写说明注释 |
| 抹掉配对 secret | `files/.dsh/remote-web-ui-registry/web.json`、`desktop.json` | `id` / `secret` 均为占位符 |
| 修正文档 | `README.md` 第 2/3/8/9/10/11 节 | 不再出现任何密钥明文，改成“怎么填” |
| 修正脚本 | `restore.ps1` 第 4 步 | 有完整凭据就复制，没有就放模板并提示待办 |
| 清理编译产物 | 3 个 `__pycache__/` | 删除（`*.pyc` 已进 `.gitignore`） |
| 加防误提交 | `.gitignore` | 忽略 `.credentials.yaml` / `node_modules` / `*.zip` / `*.log` |

扫描覆盖：全仓 139 个文件（含二进制按字节扫；`MANIFEST.json` 自身不计），模式 `sk-[A-Za-z0-9]{20,}`、`gh[pousr]_*`、`github_pat_*`、`AIza*`、`AKIA*`、`xox[baprs]-*`、`-----BEGIN ... PRIVATE KEY-----`、JWT、`Bearer <token>`，外加 6 个已知原值字符串（DeepSeek key、两个 registry secret、browser-session secret、两个 instance id）的逐字节检索。
**结果：0 命中。**

仍然包含的本机信息（私密库可接受，需要更干净可以再删）：
- ~~`files/.dsh/storages/workspace.json`~~ —— 原本含 10 个工作区路径与一条真实姓名标题，**已按你的选择整份删除**
- 若干文件里的 `C:\Users\51509\...` 路径（桌面启动器命令、dump 快照、MANIFEST）

---

## 15. 变更记录

### 2026-11-07 增量刷新（本次）

- **新增两个插件**：`@anysearch/anysearch-dsh ^0.1.8`（AnySearch 联网检索）、`@agents-anywhere/dsh-bridge-next 2.1.0`（Agent Anywhere 远程控制）。
  依赖 18 → **20**，bundle 20 → **22**，两者都在 `dependencies` 与 `dsh.profile.bundles` 双写。
- **生态影响**：AnySearch 注册 `anysearch_search` / `anysearch_batch_search` / `anysearch_capabilities`，并接管 `web_search` / `web_fetch` 的 provider；
  AA 在侧栏加「远程控制」入口，与本机原有 `dsh-remote-bridge` 的「配对手机（协议 v1）」并列。
- **验证**：AnySearch `anysearch_capabilities()` 实跑成功（返回 academic / code / finance … 域列表）；AA 在 2026-11-07 08:50 真重启后侧栏出现「远程控制」。
- **包内容**：`files/dsh-composed-config.yml` 重新 dump（1427 → **1439** 行）；`cordis.patch.yml` 只有桌宠位置变化（right 694→96、bottom 631→412）；
  `pnpm-workspace.yaml` 新增 `allowBuilds: {'@dataiku/uv': true}`；`billion-context` 0.1.210 → 0.1.212。
- **MANIFEST**：files **140** / bytes 以 `MANIFEST.json` 的 `counts.bytes` 为准 / agentPresets 24 / skillsAgents 40 / skillsClaudeJunctions 4 / bundles 22 / npmDependencies 20 / pnpmPatches 2；
  `sha256` 覆盖除 `MANIFEST.json` 外 139 个文件；脱敏扫描 139 文件、9 模式 + 6 已知原值 → **0 命中**。
- **README**：新增 §4.1（两个新插件的行为与“启用开关写在 package.json、必须真重启”的坑）、§13 四条排错（重启没生效 / 快捷方式不重启 / store 不一致 / ignored builds）、§12 两条运行态排除项。

### 2026-11-01 全量刷新（上次）

- **技能清理（18 个条目）**：`.agents\skills` 从 57 个真目录降到 **40** 个，删掉 17 个 ——
  9 个 `source-command-obsidian-*` 别名（ingest / init / link / note / notes / project / review / sync / views）+
  8 个依赖已缺失脚本（`project_kb.py`）的坏技能（source-command-evolve / kb-archive / kb-index / kb-init / kb-lint / kb-status / kb-sync / zotero-notes）；
  `.claude\skills` 的孤儿真目录 `实验数据整理` 一并删除 → 5 项变 4 项，且 4 项全是 symlink。
- **排除清单收紧**：`~/.dsh/.dsh-memory/` 与 `~/.dsh/skins/` 自本次起**整目录不入库**（旧版还收了
  `data/policy.json` 与 `skins/catppuccin/` 的 8 个文件），已从仓库删除；见 §12 与 `MANIFEST.json` 的 `exclusions`。
- **依赖**：`package.json` 实测 **18 个依赖**（旧版 MANIFEST 误记为 17），6 个版本上调：
  dshmarket ^1.73.7、@linxin666/dsh-web-all 0.4.13、@linxin666/dsh-client-ui-skill-explorer 0.4.13、
  @furongjun1999/dsh-memory 0.9.21、@michengai/dsh-skills-manager 1.2.25、billion-context 0.1.210；bundle 仍为 20 个。
- **新增文件**：`files/.dsh/remote-web-ui-registry/desktop.json`（桌面端配对记录，id/secret 同样抹成占位符）。
- **配置快照**：`files/dsh-composed-config.yml` 重新 dump，1424 → **1427 行**（本次 `dsh --profile web --dump-config` 生成）。
- **MANIFEST**：`counts` 全部按实测重算（files 140 / bytes 1408687 / agentPresets 24 / skillsAgents 40 /
  skillsClaudeReal 0 / skillsClaudeJunctions 4 / bundles 20 / npmDependencies 18 / pnpmPatches 2）；
  新增 `sha256`（除 `MANIFEST.json` 自身外 139 个文件全覆盖）与 `exclusions` 字段；
  `files` 清单补上原先漏列的 `.gitattributes`（这也是旧版 166 vs 167 的那一处差）。
- **不纳入运维脚本**：restart-dsh-web.ps1 / stop-dsh-web.ps1 / install-desktop-shortcut.ps1 / migrate-claude-to-dsh.mjs 按决定不入库。
