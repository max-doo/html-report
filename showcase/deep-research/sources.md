# 个人 Agent 报告来源记录

报告日期：2026-11-29

## 事实与口径

| 报告中的判断或数字 | 依据 | 来源 |
| :--- | :--- | :--- |
| OpenAI dot 是全天候运行的智能体，拥有自己的云电脑，可连接超过 4000 款应用 | OpenAI 官方发布页原文：“全天候运行”“拥有自己的云电脑”“连接超过 4000 款应用” | [OpenAI：dot 正式登场](https://openai.com/zh-Hans-CN/index/introducing-dots/)，2026-09-29 |
| OpenAI dot 在用户不主动协作时进行“主动研究”，使用只读工具；可通过自定义规则决定何时独立行动、何时请求批准，并在 Activity View 中追踪进度 | OpenAI 官方发布页“主动研究”“访问与权限控制”“操作审查与审批”章节 | [OpenAI：dot 正式登场](https://openai.com/zh-Hans-CN/index/introducing-dots/)，2026-09-29 |
| Meta Muse 运行在独立的 Muse Secure VM 上，拥有专属浏览器；应用关闭后仍可继续任务，遇到变化或需要批准时返回 | Meta 官方发布页对 Muse Secure VM、后台任务与敏感操作确认的说明 | [Meta：Introducing Muse](https://about.fb.com/newsroom/introducing-muse-personal-ai-agent)，2026-09-08 |
| Meta Muse 的 Sentinel 是与 Muse 系统级隔离的独立审查代理；Muse 的联网行为必须经 Sentinel 批准，敏感动作前会询问用户，并提供完整审计轨迹 | Meta 官方发布页“How We Built Safety Into Muse”相关段落 | [Meta：Introducing Muse](https://about.fb.com/newsroom/introducing-muse-personal-ai-agent)，2026-09-08（页面 2026-11-10 更新） |
| Google Gemini Spark 是 24 小时运行的云端个人 AI 代理，接入 Gmail、Google 文档、Google 演示等 Workspace 工具；高风险操作前先询问用户 | Google 官方博客原文 | [Google：Gemini 應用程式代理能力再升級](https://blog.google/intl/zh-tw/products/explore-get-answers/gemini-apps-all-up/)，2026-05-20 |
| 千问 Go 可查询和操作授权平台，执行航班延误沟通、汽车保养询价预约、淘宝价保、购物比价与本地服务联系等任务 | 中国经济网报道对千问 Go 公开演示与功能的描述 | [中国经济网：千问升级个人 AI 助理](https://www.ce.cn/cysc/newmain/yc/jsxw/202610/t20261013_3256194.shtml)，2026-10-13 |
| 豆包“小豆”于 2026-11-24 开启邀请制公测，强调主动服务、长期记忆和任务执行；可提醒补货、按时发送资料、代打生活服务电话 | 北京市人民政府网站转载北京日报报道 | [北京市人民政府：豆包“上新”](https://www.beijing.gov.cn/fuwu/lqfw/gggs/202611/t20261124_4957049.html)，2026-11-24 |

## 写作边界

- 公开资料足以支持“产品正在把执行环境、记忆、触发和权限同时产品化”这一方向判断，但不足以证明各产品在长时运行、异常恢复和第三方安全测试中的实际可靠性。
- 报告中的“四层执行栈”是研究框架，不是任何厂商公开披露的内部架构。
- “24/7”首屏数字来自厂商公开表述的组合：OpenAI 使用“全天候”，Google 使用“24 小时”，Meta 说明应用关闭后仍会继续工作；这不是独立实测的持续在线率。
- 千问 Go 的公开报道重点在可执行任务，未提供与 Meta、OpenAI 同等细粒度的权限模型说明，因此表格中明确标注披露有限。
