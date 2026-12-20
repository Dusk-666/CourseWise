# 小范围读取与增量保存

以下命令均接在 py -B scripts/context.py 后，ID 是本机课程 ID。缓存只放在用户档案目录 pdf-cache/ID，依赖 pypdf 的只有 index。首次建立课程时先用 home.py put 写入 title、source、requires、route、status。source 为真实资料目录或单份 PDF 的绝对路径。非 PDF 材料需另外核对。

- index ID 按内容摘要更新 PDF 索引，复用未变的页文本。list ID 显示相对文件名、页数及优先看原页的页码。文字缓存不代表已读懂，图和公式始终看原页。首次分批阅读，按课件内容和学校文件区分主次，勿把往年卷当主线。
- 用 home.py put 合并已核对的 map 数组，条目示例 {"ref":"讲义.pdf 第 8 页","topic":"回归（Regression）","chapter":"怎样估算价格？","depth":"判断例子","terms":["标签（label）"]}。chapter 必须是路线中的完整标题。terms 只存核实过的原文对照。变更时修订受影响的条目、失效覆盖和状态，保留其他章节，不能用空数组覆盖。全部核对完成后更新 status，再运行 reviewed ID 清除待核对提示。
- turn ID 默认给核心规则、基础、断点、最近四个薄弱和待回讲项、首个未完成章的待讲映射。临时进入指定章用 --chapter 2。提示有更早事项时按需加 --all，章末务必核清。第 0 章含全路线。对话中已有原文就不重复传。
- find ID "关键词" 默认只返八个命中片段，--pdf "子目录/a.pdf" 限定文件。pages ID --pdf "子目录/a.pdf" --span 8-11 按 PDF 文件实际页读取。turn 可带相同两项。发现资料变化先重新 index，只重看差异。缓存仅是文字，用原文件核实内容。
- save ID --resume "当前位置" --case "沿用案例" --next "下一步" --return-to "插问后接回的位置"。仅传变更字段。接回后用 --rejoin 清除插问标记。用 --weak "具体困难" 增加，--understood "同一条文本" 移除。--defer 和 --resolved 同理管理待讲项。--cover "讲义.pdf 第 8 页 · 回归（Regression）" 逐项覆盖，必须严格按 ref、空格、·、空格、topic 拼接。可重复传多项。确认讲完章节才用 --finish 2（导览为 0），同步更新断点。掌握判断有证据才改 mastery。只保存实际发生的内容，绝不写入聊天全文。
- 从新窗口恢复只用 turn。若只是日常授课，不用 show 整份档案，不要求学生重复说明。

## 保留课堂的思路

- 每轮 turn 取一堂完整范课，插问和纠错取完整对话。可传 --mode concept（新概念）、method（方法与计算）、naming（从体验到命名）、formula（公式）、derive（推导）、bridge（衔接）、answer（答疑）、correct（纠错）。临时选择不会改动档案。旧档案没有情境时，用已核实的案例和实际断点恢复，不能把示范当成学生经历。
- 交接下一轮时成组保存。例如 save ID --case "五套房的估价" --resume "已比较两次估价" --last "统一加十万元，平均平方误差从180降至80" --question "为何恰好加十万元？" --goal "固定单价，理解最佳调整量为何是平均差" --mode derive。last 记已经讲过或学生实际给出的结果，不猜掌握情况。question 记一个真实疑问，goal 用日常话写下一步要弄懂什么。无须照抄课堂对话。旧 --next 仍能读写，仅供后台。
- 传入 last、question、goal 任一项或 finish 时会替换整组交接信息，只有明确回应了原问题才加 --answered。未回应的旧问题自动转入 pending，不会随换章消失。待回讲项兑现后用 --resolved 加原文移除。--answered 只作用于当前旧 question，不会清除新问题或所有 pending。只想换下轮场景时单独 save ID --mode formula。插问用 turn ID --mode answer，必要时单独 save ID --return-to "中断位置"。答完 save ID --rejoin。临时答疑和纠错不覆盖原本的场景，若授课继续推进再更新整组信息。
