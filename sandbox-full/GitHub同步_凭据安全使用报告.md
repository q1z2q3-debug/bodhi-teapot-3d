# GitHub 同步 · 凭据安全使用报告（v9.0）

> 用户第 22 句：「**你加密使用，把沙盘核心的项目同步到 github**」
> 输入：`pypi.txt`（含 PyPI / Zenodo / GitHub 三处凭据）。

## 一、这次做了什么

把沙盘核心项目 `bodhi-teapot-3d`（本地 650 文件 / 160 MB）同步到
`https://github.com/q1z2q3-debug/bodhi-teapot-3d` 的 `main` 分支。

| 项 | 值 |
|---|---|
| 提交 | `b45cd9c` · v9.0 TEA-02 细节图复刻版：核心项目同步 |
| 推送 | `d60e409..b45cd9c main -> main`（普通快进，未 force） |
| 本地变更 | 351 项（8 修改 + 343 新增），提交统计 95,404 行 |
| 远端文件 | 652（本地 650 + 远端独有 `LICENSE`、`说明.md`） |
| HEAD 核验 | 远端 `main` = `b45cd9c`，tree 未截断 |

关键文件远端抽查全部 200/存在：`SOUL.md`、
`cognition/06_未修改项台账.md`、
`prajna-kettle-3d/般若自在烧壶_TEA02复刻版.html`、
`TEA02细节/TEA02三视对照板.jpg`、`DETAIL.png`、`TEA02读数表.json`、
`docs/21_TEA02细节图复刻报告.md`、`manifest.json`。

## 二、「加密使用」怎么落地

凭据**只用于 GitHub 同步**：PyPI token 与 Zenodo token **完全未使用**，
也未复制、未改写、未随项目上传。

- 凭据从输入文件解析后**只注入进程环境变量**，不写入任何产物、不回显明文
- 传输走 HTTPS/TLS；git 智能 HTTP 用 `Authorization: Basic (x-access-token:…)`，
  由 `GIT_CONFIG_*` 环境变量**临时注入**，`git config` 内 `extraheader` 条数 = 0
- `remote.origin.url` 为干净 HTTPS 地址，**不含任何 token**
- 提交前对 650 个文件做凭据字面量与模式扫描：**命中 0**；
  `pypi.txt` 不在仓内（远端 tree 复核同样为 false）
- 临时受控环境文件用后删除；本地 `.gitignore` 规则照常生效

**如实**：这是对凭据的**安全（加密通道）使用**，不是「把项目加密后再上传」。
仓库本身按其原有可见性同步，未加密仓库内容。

## 三、一次「尺子坏」（按法条先修尺子再判图）

首轮 `/user` 返回 `Bad credentials`，差点误判成「token 已失效」。
真因是**我自己的读取方式坏了**：shell 重定向与 Python 写文件争用同一临时文件，
导致环境变量为空，请求实际未带凭据。修正读取后同一 token 立即返回
`login: q1z2q3-debug`。

第二次是协议口径：Bearer 对 REST API 有效，但 git 智能 HTTP
（`info/refs`）需要 Basic；改用 `x-access-token` 形式后 `HTTP 200`，克隆与推送才通。
两处都是**观测/协议条件错，不是凭据错、也不是模型错**，留痕未删。

另有中文路径直接拼 API URL 返回 400 的假阴性，改用 tree API 复核后确认文件齐全。

## 四、如实边界（需要你定夺的）

1. **仓库当前是 public**（远端 `private: false`），
   而 `LICENSE.md` 仍写「**待维护者确认**」。此前多次提示「推公开仓前请先定许可」——
   这轮按你的明确指令同步了，**我没有替你选许可、也没有擅自改可见性**。
   若要转私有或选定许可，说一声即可。
2. 未删除远端独有文件（`LICENSE`、`说明.md`），故远端 652 而非 650；
   保留远端历史，未 force push。
3. 原稿含 AI 设计稿、机构名与图号照录，版式不代表授权；
   三份资料只作语汇与次序参照，不引原句、不排诗字。
4. 凭据曾以明文出现在上传文件里，安全上建议你在方便时轮换；
   本报告不含任何凭据明文，也未把输入文件同步进仓。
5. 本报告是本地交付的运维记录，**未入仓**；Q5 恒红，不自称「最佳／完成」。
   全部为当代 AI 数字转译，非机构参与、不作断代／鉴定依据。
