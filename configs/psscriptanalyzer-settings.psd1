# 工程基线的唯一配置：由采用工程的统一入口同步到仓根，不在仓内修改。
# PSScriptAnalyzer 默认规则集，告警与错误算失败；格式取其自带的 OTBS 预设（PoshCode 风格指南推荐的大括号写法）。
# 关闭两条：工作区的 PowerShell 都是独立脚本，内部函数不是对外 cmdlet，不提供 -WhatIf／-Confirm；
# 界面提示按终端输出规范直接写到控制台，Write-Host 自 PowerShell 5 起写入信息流，可重定向。
@{
    IncludeDefaultRules = $true
    Severity            = @('Error', 'Warning')
    ExcludeRules        = @('PSUseShouldProcessForStateChangingFunctions', 'PSAvoidUsingWriteHost')
    Rules               = @{
        PSPlaceOpenBrace           = @{
            Enable             = $true
            OnSameLine         = $true
            NewLineAfter       = $true
            IgnoreOneLineBlock = $true
        }
        PSPlaceCloseBrace          = @{
            Enable             = $true
            NewLineAfter       = $false
            IgnoreOneLineBlock = $true
            NoEmptyLineBefore  = $false
        }
        PSUseConsistentIndentation = @{
            Enable              = $true
            Kind                = 'space'
            PipelineIndentation = 'IncreaseIndentationForFirstPipeline'
            IndentationSize     = 4
        }
        PSUseConsistentWhitespace  = @{
            Enable                                  = $true
            CheckInnerBrace                         = $true
            CheckOpenBrace                          = $true
            CheckOpenParen                          = $true
            CheckOperator                           = $true
            CheckPipe                               = $true
            CheckPipeForRedundantWhitespace         = $false
            CheckSeparator                          = $true
            CheckParameter                          = $false
            IgnoreAssignmentOperatorInsideHashTable = $true
        }
        PSAlignAssignmentStatement = @{
            Enable         = $true
            CheckHashtable = $true
        }
        PSUseCorrectCasing         = @{
            Enable = $true
        }
    }
}
