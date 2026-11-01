# DSH 配置还原脚本 —— 在新电脑上把备份包写回 ~/.dsh 并装依赖
# 用法: cd <备份包目录>; powershell -ExecutionPolicy Bypass -File .\restore.ps1
#       可选: -TargetHome D:\other-user  -SkipInstall
param(
  [string]$TargetHome = $env:USERPROFILE,
  [switch]$SkipInstall
)
$ErrorActionPreference = 'Stop'
$here    = Split-Path -Parent $MyInvocation.MyCommand.Path
$files   = Join-Path $here 'files'
$dshHome = Join-Path $TargetHome '.dsh'
$stamp   = Get-Date -Format 'yyyyMMdd-HHmmss'

function Step([string]$m) { Write-Host ""; Write-Host "== $m ==" -ForegroundColor Cyan }

Step "1/6 检查 dsh 与 pnpm"
$dsh = Get-Command dsh -ErrorAction SilentlyContinue
if (-not $dsh) { throw "未找到 dsh，请先执行: npm i -g @deepseek-ai/dsh@0.2.1-rc.5" }
Write-Host ("dsh      -> " + $dsh.Source)
Write-Host ("version  -> " + (& dsh --version))
$pnpm = Get-Command pnpm -ErrorAction SilentlyContinue
if (-not $pnpm) { Write-Warning "未找到 pnpm，请先执行: npm i -g pnpm@11.22.0（然后重跑本脚本）" }

Step "2/6 备份现有配置并写入 ~/.dsh"
New-Item -ItemType Directory -Force -Path $dshHome | Out-Null
foreach ($rel in @("profiles\web\cordis.patch.yml", "profiles\web\package.json", "profiles\web\pnpm-workspace.yaml", ".credentials.yaml")) {
  $cur = Join-Path $dshHome $rel
  if (Test-Path $cur) {
    $bak = "$cur.bak-$stamp"
    Copy-Item $cur $bak -Force
    Write-Host ("  备份 " + $rel + " -> " + (Split-Path -Leaf $bak))
  }
}
Copy-Item -Path (Join-Path $files ".dsh\*") -Destination $dshHome -Recurse -Force
Write-Host "  已写入 ~/.dsh 配置（不含 node_modules）"

Step "3/6 复制技能目录 + 重建连接点"
foreach ($pair in @(@(".agents\skills", ".agents\skills"), @(".claude\skills", ".claude\skills"))) {
  $src = Join-Path $files $pair[0]
  $dst = Join-Path $TargetHome $pair[1]
  if (Test-Path $src) {
    New-Item -ItemType Directory -Force -Path $dst | Out-Null
    Copy-Item -Path (Join-Path $src "*") -Destination $dst -Recurse -Force
    $n = (Get-ChildItem $dst -Directory).Count
    Write-Host ("  " + $pair[1] + " -> " + $n + " 个技能")
  }
}

# 源机器上这 4 个 .claude 技能是指向 .agents 的同名目录的连接点（Windows symlink），
# 链接目标含绝对路径，换机器必失效 —— 这里按本机路径重新建 Junction。
$linkNames = @('experiment-data-tidy','find-skills','gongwen-skill','maintaining-windows-health')
$agentsSkills = Join-Path $TargetHome ".agents\skills"
$claudeSkills = Join-Path $TargetHome ".claude\skills"
New-Item -ItemType Directory -Force -Path $claudeSkills | Out-Null
foreach ($n in $linkNames) {
  $src = Join-Path $agentsSkills $n
  $dst = Join-Path $claudeSkills $n
  if (Test-Path $src) {
    if (Test-Path $dst) { (Get-Item $dst -Force).Delete() }
    New-Item -ItemType Junction -Path $dst -Target $src | Out-Null
    Write-Host ("  junction " + $n + " -> " + $src)
  }
}

Step "4/6 写入凭据（仓库不含密钥）"
$cred    = Join-Path $here 'secrets\.credentials.yaml'
$example = Join-Path $here 'secrets\credentials.example.yaml'
$target  = Join-Path $dshHome ".credentials.yaml"
if (Test-Path $cred) {
  Copy-Item $cred $target -Force
  Write-Host "  已从本地完整备份复制 .credentials.yaml（含真实密钥）"
} else {
  if (-not (Test-Path $target) -and (Test-Path $example)) { Copy-Item $example $target -Force }
  Write-Warning "  仓库内不含任何密钥：已放一份模板到 ~/.dsh/.credentials.yaml"
  Write-Warning "  待办: 把模板里的 __FILL_ME__ 换成真实值，并填 cordis.patch.yml:30 与 remote-web-ui-registry/web.json / desktop.json"
}

Step "5/6 修正 dshCommand 为本机路径"
$patch = Join-Path $dshHome 'profiles\web\cordis.patch.yml'
if (Test-Path $patch) {
  $lines = Get-Content -LiteralPath $patch
  for ($i = 0; $i -lt $lines.Count; $i++) {
    if ($lines[$i] -match "^(\s*)dshCommand:") {
      $lines[$i] = $Matches[1] + "dshCommand: '" + $dsh.Source + "'"
      Write-Host ("  dshCommand -> " + $dsh.Source)
    }
  }
  [System.IO.File]::WriteAllText($patch, ($lines -join "`r`n"), (New-Object System.Text.UTF8Encoding($false)))
}

Step "6/6 安装插件依赖（pnpm，会自动应用 patches/ 下两个本地补丁）"
$webProfile = Join-Path $dshHome 'profiles\web'
if ($SkipInstall) {
  Write-Host "  已跳过。稍后手动执行: cd `"$webProfile`"; pnpm install"
} elseif (Get-Command pnpm -ErrorAction SilentlyContinue) {
  Push-Location $webProfile
  try { pnpm install } finally { Pop-Location }
  Write-Host "  依赖安装完成"
} else {
  Write-Warning "  跳过 pnpm install（没有 pnpm）"
}

Write-Host ""
Write-Host "== 完成，接下来手动处理 ==" -ForegroundColor Green
Write-Host "1) 启动: dsh web   （GUI: http://127.0.0.1:8088）"
Write-Host "2) 工作区列表是源机器的路径（D:\test\... 等），建议删除 ~/.dsh/storages/workspace.json 让新机器重建，"
Write-Host "   或逐条改成本机真实目录后再启动。"
Write-Host "3) 密钥全在仓库外：按 README 第 8 节填 .credentials.yaml / cordis.patch.yml:30 / web.json 与 desktop.json，图像生成的 key 在设置卡里填。"
Write-Host "4) 余额/模型验证: 设置 -> 通用 里应显示 deepseek-official / deepseek-flash / reasoning max。"
