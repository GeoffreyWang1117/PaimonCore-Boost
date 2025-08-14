# 🔍 GitHub Pages 部署问题诊断

Write-Host "🔍 PaimonCore Boost - GitHub Pages 部署诊断" -ForegroundColor Cyan
Write-Host "=================================================" -ForegroundColor Yellow

# 1. 检查本地文件结构
Write-Host "`n📂 步骤1: 检查关键文件是否存在..." -ForegroundColor Green
$requiredFiles = @("index.html", "mobile.html", ".github/workflows/pages.yml")
foreach ($file in $requiredFiles) {
    if (Test-Path $file) {
        $size = (Get-Item $file).Length
        Write-Host "✅ $file ($size bytes)" -ForegroundColor Green
    } else {
        Write-Host "❌ $file (缺失)" -ForegroundColor Red
    }
}

# 2. 检查Git状态
Write-Host "`n📋 步骤2: 检查Git仓库状态..." -ForegroundColor Green
try {
    $gitStatus = git status --porcelain
    if ($gitStatus) {
        Write-Host "⚠️ 存在未提交的更改:" -ForegroundColor Yellow
        git status --short
    } else {
        Write-Host "✅ 工作目录干净" -ForegroundColor Green
    }
    
    $remoteUrl = git remote get-url origin
    Write-Host "✅ 远程仓库: $remoteUrl" -ForegroundColor Green
    
    $currentBranch = git branch --show-current
    Write-Host "✅ 当前分支: $currentBranch" -ForegroundColor Green
    
} catch {
    Write-Host "❌ Git命令执行失败: $_" -ForegroundColor Red
}

# 3. 检查index.html内容
Write-Host "`n🌐 步骤3: 检查index.html内容..." -ForegroundColor Green
if (Test-Path "index.html") {
    $content = Get-Content "index.html" -Raw
    if ($content.Contains("<title>") -and $content.Contains("PaimonCore")) {
        Write-Host "✅ index.html 包含正确的页面标题" -ForegroundColor Green
    } else {
        Write-Host "⚠️ index.html 可能存在内容问题" -ForegroundColor Yellow
    }
    
    if ($content.Contains("chart.js") -or $content.Contains("Chart.js")) {
        Write-Host "✅ 检测到图表库引用" -ForegroundColor Green
    }
    
    $htmlSize = (Get-Item "index.html").Length
    Write-Host "📊 index.html 大小: $htmlSize bytes" -ForegroundColor Cyan
}

# 4. 检查GitHub Actions配置
Write-Host "`n⚙️ 步骤4: 检查GitHub Actions配置..." -ForegroundColor Green
$workflowFiles = Get-ChildItem ".github/workflows/" -Filter "*.yml" 2>$null
if ($workflowFiles) {
    foreach ($workflow in $workflowFiles) {
        Write-Host "✅ 找到工作流: $($workflow.Name)" -ForegroundColor Green
        $workflowContent = Get-Content $workflow.FullName -Raw
        if ($workflowContent.Contains("github-pages")) {
            Write-Host "  └─ 包含GitHub Pages部署配置" -ForegroundColor Cyan
        }
    }
} else {
    Write-Host "❌ 未找到GitHub Actions工作流文件" -ForegroundColor Red
}

# 5. 生成诊断URL
Write-Host "`n🌐 步骤5: GitHub Pages相关链接..." -ForegroundColor Green
$repoUrl = "https://github.com/GeoffreyWang1117/PaimonCore-Boost"
$pagesUrl = "https://geoffreywang1117.github.io/PaimonCore-Boost/"
$actionsUrl = "$repoUrl/actions"
$settingsUrl = "$repoUrl/settings/pages"

Write-Host "📱 仓库地址: $repoUrl" -ForegroundColor Cyan
Write-Host "🌐 Pages地址: $pagesUrl" -ForegroundColor Cyan
Write-Host "⚙️ Actions页面: $actionsUrl" -ForegroundColor Cyan
Write-Host "🔧 Pages设置: $settingsUrl" -ForegroundColor Cyan

# 6. 常见问题和解决方案
Write-Host "`n💡 常见问题排查:" -ForegroundColor Green
Write-Host "1. 检查仓库设置 -> Pages -> Source 是否设为 'GitHub Actions'" -ForegroundColor Yellow
Write-Host "2. 确认仓库是Public或者有GitHub Pro账户" -ForegroundColor Yellow
Write-Host "3. 查看Actions页面是否有工作流运行记录" -ForegroundColor Yellow
Write-Host "4. 检查工作流是否成功完成(绿色勾号)" -ForegroundColor Yellow

# 7. 测试本地页面
Write-Host "`n🧪 步骤6: 测试本地页面..." -ForegroundColor Green
$testPort = 8080
try {
    Write-Host "正在本地测试页面..." -ForegroundColor Cyan
    $pythonExists = Get-Command python -ErrorAction SilentlyContinue
    if ($pythonExists) {
        Write-Host "✅ 可以使用以下命令本地测试:" -ForegroundColor Green
        Write-Host "   python -m http.server $testPort" -ForegroundColor Cyan
        Write-Host "   然后访问: http://localhost:$testPort" -ForegroundColor Cyan
    } else {
        Write-Host "⚠️ 未检测到Python，可以使用其他HTTP服务器工具" -ForegroundColor Yellow
    }
} catch {
    Write-Host "⚠️ 无法启动本地测试服务器" -ForegroundColor Yellow
}

# 8. 创建快速修复建议
Write-Host "`n🔧 快速修复建议:" -ForegroundColor Green

$fixCommands = @"
# 如果Pages未启用，请手动在GitHub设置中启用
# 1. 进入仓库 -> Settings -> Pages
# 2. Source 选择 'GitHub Actions'
# 3. 保存设置

# 如果工作流失败，可以尝试重新触发
git commit --allow-empty -m "🔄 Trigger GitHub Pages deployment"
git push origin main
"@

Write-Host $fixCommands -ForegroundColor Cyan

# 9. 实时状态检查
Write-Host "`n📊 最终状态检查:" -ForegroundColor Green
$allGood = $true

if (-not (Test-Path "index.html")) {
    Write-Host "❌ 缺少index.html" -ForegroundColor Red
    $allGood = $false
}
if (-not (Test-Path ".github/workflows")) {
    Write-Host "❌ 缺少GitHub Actions配置" -ForegroundColor Red
    $allGood = $false
}

if ($allGood) {
    Write-Host "✅ 所有必需文件都存在，部署应该可以工作!" -ForegroundColor Green
    Write-Host "🕐 请等待5-10分钟让GitHub Actions完成部署" -ForegroundColor Cyan
} else {
    Write-Host "⚠️ 发现问题，请根据上述建议进行修复" -ForegroundColor Yellow
}

Write-Host "`n🎉 诊断完成!" -ForegroundColor Magenta
$openActions = Read-Host "是否打开GitHub Actions页面查看部署状态？(y/n)"
if ($openActions -eq 'y') {
    Start-Process $actionsUrl
}
