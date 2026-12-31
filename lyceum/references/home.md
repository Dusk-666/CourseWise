# 本机学习主页

使用本 Skill 目录下的 scripts/home.py，Windows 用 py，其他系统用 python3，需 Python 3.10+，无须安装包。相对命令均从 Skill 根目录执行。不同用户默认按操作系统账户隔离，同一人跨课程使用相同基础课名称。共用系统账户时，为不同使用者分别指定环境变量 TEACH_COURSE_HOME 指向各自私有目录，每条命令保持一致。

1. 运行 `py scripts/home.py list`，按课程名和资料路径匹配稳定的英文小写 ID。续课或学生说已保存时运行 `py scripts/context.py turn ID`。不要把基础课水平当成本课掌握程度。
2. 新建时在工作区写 UTF-8 JSON，再运行 `py scripts/home.py put ID 文件路径`。下面是格式示例，按实际材料替换。没有必需前置课可用空对象。尽量复用“高等数学”“数据结构”“计算机网络”等标准名称，避免相同课程不同简称。只列确实用得上的科目，不照搬示例。

```json
{
  "title":"机器学习（Machine Learning）",
  "source":"课程目录绝对路径",
  "requires":{"高等数学":"需要根据曲线的倾斜方向调整数值。"},
  "route":["从一套房子看到整个过程","怎样估算价格？"],
  "status":"已备课",
  "resume":"第 0 章 · 从一套房子看到整个过程",
  "map":[{"ref":"a.pdf 第 8 页","topic":"回归（Regression）","chapter":"怎样估算价格？","depth":"理解定义并判断例子"}]
}
```

3. 仅在学生需要基础自评面板时运行 `py scripts/home.py open ID --link` 获取当前本机链接，给学生可点击的链接。用户要直接打开时去掉 --link 调起默认浏览器。不要把 home.html 当作独立文件打开。仅回环地址，闲置两小时退出，失效后重开。面板保存自评到本机，不能自动向聊天发送消息，提醒学生保存后回聊天说“继续”。已要求直接讲时可同时开始导览。
4. 日常进度用 context.py save 增量保存。仅批量迁移时才用 put 合并变更字段。示例：
```json
{"done":["从一套房子看到整个过程"],"mastery":{},"resume":"怎样估算价格？ · 已解释面积，接下来算一次误差","covered":["a.pdf 第 8 页 · 回归（Regression）"],"pending":["介绍平方后再回应能否取绝对值"]}
```

字段按顶层替换，先 show 并保留要更新的数组或字典中的其他内容。done、mastery 键要与 route 标题完全一致。掌握程度无依据留空。covered 要能与 map 对应，pending 是教师待讲事项，weak 和 weakness_history 由 context.py 维护，不用 put 修改。调整路线时同步迁移受影响的字段。不可把 show 返回的共享字段回写。put 后 show 核对。档案默认保存在用户目录 .teach-course 内，清单太长可另存相邻文件并在档案记录路径。无本机脚本能力时在对话中提供相同选项，说明无法持久保存。
