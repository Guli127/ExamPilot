# ExamPilot - AI 对话记录（Claude Code）

这份记录导出自 Gloria 和 AI 编程助手 Claude Code 的对话，记录了 ExamPilot 从第一版到按规格书重做、再到小组分工的全过程，可作为项目中使用生成式 AI 的证据。

- **Gloria**：提问和要求
- **Claude**：AI 的回答
- *斜体的「操作」行*：AI 对 ExamPilot 文件做了什么（创建、修改、运行测试）

注：附件只列出文件名，原文见项目文件夹。
AI 的思考过程、工具输出等后台内容没有收录。

---

## Gloria  <sub>2026-10-02 19:30 (HKT)</sub>

I am an A-Level/IGCSE teacher. I want to create a Python command-line application called ExamPilot.

The purpose is to help teachers manage past exam questions and student performance.

The application should allow teachers to:
1. Add and view exam questions (question ID, paper ID, topic, max marks, difficulty)
2. Search questions by topic or difficulty
3. Record student results (student ID, topic, score, max marks)
4. Analyse performance and calculate percentages per topic
5. Generate a simple revision plan based on weaker topics

Data should be stored locally using JSON or CSV files.

The program should use a simple numbered menu, validate input, and handle errors without crashing.

Please implement it in Python and organise the code into logical functions.

---

## Claude  <sub>2026-10-02 19:30 (HKT)</sub>

I'll build this as a single, well-organised Python file in a new `Desktop\ExamPilot` folder. It will use JSON storage and only the standard library.

*操作：创建/覆盖文件 `exampilot.py`*

*操作：修改文件 `exampilot.py`*

Now I'll test it end-to-end with scripted input, deliberately including some invalid entries.

*操作：运行命令：Run ExamPilot with scripted test input*

Everything worked. Next I'll check two failure cases: a corrupted data file, and input ending partway through a prompt.

I've built ExamPilot as a single Python file, `exampilot.py`, in `Desktop\ExamPilot`. I ran it end-to-end with scripted input, including deliberately wrong entries, and all six menu options worked. The program never crashed. It only uses the standard Python library, so you don't need to install anything. To start it:

```
python exampilot.py
```

**Menu:**

| # | Option | What it does |
|---|---|---|
| 1 | Add question | Takes question ID, paper ID, topic, max marks and difficulty (Easy/Medium/Hard). It won't accept a question ID that's already used. |
| 2 | View questions | Shows all questions in a table, sorted by topic. |
| 3 | Search | Searches by topic (part of a name works, e.g. "arr" finds "Arrays"), by difficulty, or by both. |
| 4 | Record result | Takes student ID, topic, score and max marks. A score above the max is rejected, and the date is saved automatically. |
| 5 | Analyse | Gives a percentage per topic for one student or the whole class, weakest topics first. Topics under 60% are marked **WEAK**. |
| 6 | Revision plan | Lists one student's weak topics in order with a priority, then suggests matching questions from your question bank. You can save the plan as a `.txt` file. |

**How the revision plan chooses questions:**
- **Below 40%:** it recommends Easy questions first, to build confidence.
- **40–60%:** it recommends Medium questions.
- **60% and above:** the topic is listed as "keep-warm" for light review only.
- If a weak topic has no questions in the bank yet, the plan says so.

You can change the 60% cut-off and the number of suggested questions per topic (3) at the top of the file.

**Data and error handling:**
- Data is saved as JSON files in a `data/` folder next to the script, created on first use. I removed my test data, so you start with an empty bank.
- If you type something invalid (letters where a number should be, an empty field, an out-of-range number or menu choice), the program explains the problem and asks again.
- Topic names are matched regardless of capitals, so "arrays" is stored as the existing "Arrays" and your analysis isn't split across two spellings. Student IDs are converted to capitals (`s001` becomes `S001`).
- If a data file is damaged, it's renamed to `.corrupt` and the program starts with an empty list instead of crashing. I tested this.
- Ctrl+C cancels the current task and takes you back to the menu.

If you'd like to go further, two natural next steps would be importing a class's results from a CSV file, or linking each result to a specific question ID rather than just a topic.

---

## Gloria  <sub>2026-10-02 19:36 (HKT)</sub>

I couldn't find that file

---

## Claude  <sub>2026-10-02 19:36 (HKT)</sub>

*操作：运行命令：Check file location and whether Desktop is redirected to OneDrive*

The file exists, but your on-screen desktop may actually be a OneDrive folder. I'll check where Windows points "Desktop".

*操作：运行命令：Move ExamPilot to the real Desktop and test it runs there*

*操作：运行命令：Verify copy on real Desktop and run it*

The file moved successfully. Only the old folder, now empty, was left behind because my terminal was still open inside it. I'll test the program in its new location and remove that empty folder.

*操作：运行命令：Run ExamPilot from new location and remove empty old folder*

Sorry, that was my mistake. I saved it to `C:\Users\grui6\Desktop`, but your desktop is actually `D:\HuaweiMoveData\Users\grui6\Desktop`, probably moved there by the Huawei data migration. The two folders have the same name, so I didn't notice.

The file is now on your real desktop:

**`D:\HuaweiMoveData\Users\grui6\Desktop\ExamPilot\exampilot.py`**

You should see an **ExamPilot** folder on your desktop. I ran the program from there and it starts and exits normally. To use it, open a terminal in that folder and run:

```
python exampilot.py
```

There's one leftover: an empty `ExamPilot` folder in `C:\Users\grui6\Desktop`. I couldn't delete it because VS Code still has it open. It's harmless, so you can delete it after closing that VS Code window.

I've also saved your real desktop location to memory so I use the right folder next time.

---

## Gloria  <sub>2026-10-02 20:11 (HKT)</sub>

> 📎 附件：`specification.md`

Read `specification.md` and implement the ExamPilot application according to all the requirements in the document.

Create the actual Python files, using a simple command-line interface and local JSON storage. Follow the functional requirements, constraints, and evaluation criteria. Keep the code clear and organised.

After implementation, review the code against the specification and briefly report the files created and any incomplete requirements or limitations.

---

## Claude  <sub>2026-10-02 20:12 (HKT)</sub>

I'll rebuild ExamPilot to match the specification. The main changes are question text, results linked to Question IDs, a new practice-set feature, separate modules (NFR-03) and an automated test suite for the evaluation plan.

*操作：运行命令：Check current ExamPilot folder and Python version*

You've reorganised the folder into stages. I'll look inside each one before writing anything.

*操作：运行命令：List contents of the ExamPilot stage folders*

The specification is in `T2`, so I'll build the new version there and leave T1's version untouched for comparison.

*操作：创建/覆盖文件 `T2\exampilot\__init__.py`*

*操作：创建/覆盖文件 `T2\exampilot\storage.py`*

*操作：创建/覆盖文件 `T2\exampilot\questions.py`*

*操作：创建/覆盖文件 `T2\exampilot\results.py`*

*操作：创建/覆盖文件 `T2\exampilot\analysis.py`*

*操作：创建/覆盖文件 `T2\exampilot\planning.py`*

*操作：创建/覆盖文件 `T2\exampilot\inputs.py`*

Next, the menu module and the entry point:

*操作：创建/覆盖文件 `T2\exampilot\app.py`*

*操作：创建/覆盖文件 `T2\main.py`*

I'll tidy two clumsy spots in the practice-set handler before testing.

*操作：修改文件 `T2\exampilot\app.py`*

*操作：修改文件 `T2\exampilot\app.py`*

*操作：修改文件 `T2\exampilot\app.py`*

*操作：修改文件 `T2\exampilot\app.py`*

Now the automated tests. Each one maps to a row of the evaluation plan in section 10.

*操作：创建/覆盖文件 `T2\tests\test_exampilot.py`*

*操作：运行命令：Run the ExamPilot test suite*

All 31 tests pass. Next I'll run a session by hand to check the screens actually read well, not just that the tests pass.

*操作：运行命令：Run a manual session and show analysis, plan and practice set output*

The output reads well. A short README will help another teacher (or an assessor) run it:

*操作：创建/覆盖文件 `T2\README.md`*

I've built ExamPilot in your `ExamPilot\T2` folder, next to `specification.md`. Every requirement in the specification is implemented. 31 automated tests pass, covering all 12 rows of the evaluation plan, and a full test session ran without crashing. I didn't touch your `T0` and `T1` folders, so you can still compare the stages.

To run it, open a terminal in the `T2` folder and type `python main.py`. To run the tests, type `python -m unittest discover tests -v`.

**Files created** (all inside `T2`):

| File | What it does |
|---|---|
| `main.py` | Starts the program |
| `exampilot/app.py` | The 7-option menu, one function per option |
| `exampilot/inputs.py` | Checks typed input and asks again if it's wrong |
| `exampilot/questions.py` | Adding, viewing and searching questions (FR-01 to FR-03) |
| `exampilot/results.py` | Recording results (FR-04) |
| `exampilot/analysis.py` | Topic percentages and weak topics (FR-05, FR-06) |
| `exampilot/planning.py` | Revision plans and practice sets (FR-07, FR-08) |
| `exampilot/storage.py` | Saving to and loading from the JSON files |
| `tests/test_exampilot.py` | The automated tests |
| `README.md` | How to run it, plus the file layout |

**What changed from the T1 version, to match the specification:**
- Questions now include the question text.
- A result is now recorded against a Question ID, which must exist in the question bank. The topic and maximum marks are taken from that question automatically, so they can't be typed inconsistently.
- Option 7 is the new practice set. The Student ID is optional; if you give one, it picks questions that student hasn't attempted yet before ones they have.
- The data folder and both JSON files are created automatically when the program starts.

**Small additions that go beyond the spec:**
- The practice set has an "Any difficulty" option.
- Revision plans and practice sets can be saved as text files.
- A damaged data file is renamed to `.corrupt` rather than crashing the program.
- Typing a topic name in different capitals reuses the existing spelling.

**Interpretations and limitations:**
1. **Weak topics for the whole class.** The spec defines a weak topic per student. In the whole-class view, I mark a topic as weak when the class's combined marks are below 60%.
2. **Whole marks only.** Scores must be whole numbers, so half marks like 2.5 are rejected. The spec just says "number".
3. **No edit or delete.** The spec doesn't ask for it, so a mistake has to be fixed by editing the JSON file directly.
4. **Date is automatic.** Each result is dated the day you enter it, so you can't record results from an earlier date.
5. **Single-line question text.** Question text must be typed on one line. Long text displays correctly but can't contain line breaks or diagrams.
6. **Student IDs aren't checked against a class list.** A typo like `S01` instead of `S001` creates a new student.
7. **Small question banks.** If a topic has few questions, the revision plan may suggest one the student has already done. It's marked "(already attempted)".
8. **One user at a time.** Two people using the same data folder at once could overwrite each other's changes.

---

## Gloria  <sub>2026-10-16 16:04 (HKT)</sub>

> 📎 附件：`ExamPilot Group Project.md`

> 📎 附件：`INT6181 Group Project Requirements_v2.md`

> 📎 附件：`INT6181_Applied_Programming_with Python.md`

请查看文档和之前完成的内容，我们组6个人，帮我们分工

---

## Claude  <sub>2026-10-16 16:05 (HKT)</sub>

*操作：运行命令：Check current state of the ExamPilot folder*

Written for：你们 6 人小组（可以直接转发到群里）。

#### 先说现状：代码已经完成大半，所以分工重点要放在别处

T2 版本已经满足 Satisfactory 档：有 `main.py`、README、按模块拆分的代码，以及 31 个测试。课程评分里，"Technical Depth"（技术深度）占 **55%**，后面几档要求的东西你们还缺：

| 档次 | 要求 | 现状 |
|---|---|---|
| Satisfactory | 模块化 | ✅ 已完成 |
| Good | Specification（需求规格）+ Testing（测试） | ⚠️ 已有，但还需要整理成**看得见的证据** |
| Excellent | Documentation（文档）+ Code review（代码审查） | ❌ 还没做 |
| Bonus（加分） | 用 AI 做 specification、测试、CI/CD、文档、代码审查 | ❌ 还没做 |

还有一个容易忽略的要求：每人的 Individual Report（个人报告）要写**自己具体做了什么**。所以每个人必须真正负责一块，并且有实际产出，不能只写"一起讨论"。

另外，你们手上有一个很好的故事：**T0 想法 → T1 随口一句 prompt → T2 写规格书再让 AI 实现**。这正好可以作为 Methodology（方法论）部分的主线，用来说明"规格书越清楚，AI 写出的代码越好"。

#### 6 人分工

建议每人负责一个模块：读懂它、改进它、为它写测试和文档，并在演示中讲它。

| 角色 | 负责的代码 | 主要任务 | 关键产出 |
|---|---|---|---|
| **A. 组长 / 产品负责人** | `main.py`、`app.py`（菜单） | 定义问题和产品（对应 Originality 原创性 10%）；建 GitHub 仓库，管理合并；统筹演示视频；最后打包提交 | 仓库和提交记录、演示总流程、`groupN_project.zip` |
| **B. 题库模块** | `questions.py`、`inputs.py` | 新增**编辑/删除题目**功能；准备一套真实的 9618 演示题库（20–30 题，覆盖 5–6 个 Topic） | 新功能和测试、`data/questions.json` 演示数据 |
| **C. 成绩与存储** | `results.py`、`storage.py` | 新增**从 CSV 批量导入全班成绩**（直接回应评分里的"文件输入"）；支持录入时指定日期 | CSV 导入功能、示例 `results.csv`、测试 |
| **D. 分析与推荐算法** | `analysis.py`、`planning.py` | 讲清楚并改进算法：60% 阈值、难度怎么推荐、优先推荐没做过的题；全班视图增加"每个 Topic 有几个学生偏弱" | 算法说明、改进代码和测试 |
| **E. 测试与 CI/CD** | `tests/` | 做测试计划表，把规格书第 10 节逐条对应到测试；用 AI 生成补充测试（加分项）；用 coverage 生成覆盖率报告；配 GitHub Actions，每次提交自动跑测试 | 测试计划、覆盖率报告、CI 配置 |
| **F. 文档与代码审查** | `specification.md`、`README.md` | 根据 B/C/D 的新功能更新规格书到 v1.1；补全 docstring；组织**AI 代码审查和组员互审**，并记录"发现了什么、怎么修的"；写 T0→T1→T2 的对比分析 | 规格书 v1.1、审查记录、AI 使用日志 |

几点说明：
- **B、C、D 的新功能限定在这三个。** 它们正好对应目前已知的局限，不要再继续加功能。
- **代码审查要留下证据。** 每个改动都开一个分支提 PR（Pull Request），由另一位组员加 AI 审查后再合并。PR 记录本身就是 code review 和版本控制的证据，F 负责督促执行。
- coverage 是第三方工具，只在开发时用，程序本身仍然只用标准库。在报告里注明来源即可。

#### 演示视频（15 分钟）

| 时间 | 内容 | 谁讲 |
|---|---|---|
| 2 分钟 | Introduction 和问题描述：老师的真实痛点 | A |
| 2 分钟 | Methodology：规格书 → AI → 测试 → 审查，加上 T0/T1/T2 对比 | F |
| 4 分钟 | Live demo（现场演示）：题库 → 录成绩 → 分析 → 复习计划 → 练习集 | A 操作，B/C 补充 |
| 5 分钟 | **技术部分，5 张 slide，每人 1 张**：模块化（B）、文件输入与错误处理（C）、算法（D）、测试与 CI（E）、文档与代码审查（F） | B–F |
| 2 分钟 | Conclusion 和局限 | A |

技术部分要求"最多 5 张 slide、5 分钟"，正好由 B–F 五人各讲一张，A 负责开头和结尾，每人都有上镜内容。

#### 报告
- **个人报告**（每人至少 600 字，PDF）：每人写自己负责的那一行，事实素材来自自己的 PR 和测试。
- **小组报告**：课程大纲写了 3000 字的小组报告，占 30%，但 Project Requirements v2 里没有提到。**请向老师确认一下。** 如果需要写，就按上面 6 个角色分章节，每人约 500 字。

#### 时间安排（拿到截止日期后我可以换成具体日期）
1. **第 1 周**：A 建好仓库，F 定下 PR 流程，所有人读懂自己负责的模块。
2. **第 2–3 周**：B/C/D 开发新功能，E 配好 CI，F 更新规格书并组织审查。
3. **第 4 周**：冻结代码，录制演示，各自写报告，A 打包提交。

如果需要，我可以把这份分工存成 md 文件方便发群，或者帮 E 先把 GitHub Actions 配置写好。

---

## Gloria  <sub>2026-10-16 16:12 (HKT)</sub>

好的，先存md文件

---

## Claude  <sub>2026-10-16 16:12 (HKT)</sub>

*操作：创建/覆盖文件 `ExamPilot_分工.md`*

Written for：你们 6 人小组。

已经存好了：`D:\HuaweiMoveData\Users\grui6\Desktop\ExamPilot\ExamPilot_分工.md`，就在桌面的 ExamPilot 文件夹里，和 T0、T1、T2 放在一起。

内容和刚才的方案一致，只去掉了只写给你的话。另外在末尾加了一份 **Moodle 提交清单**（按课程要求整理的勾选框），方便组长最后逐项核对。

拿到截止日期后，可以告诉我，我把"第 1–4 周"换成具体日期。

---

## Gloria  <sub>2026-10-16 16:18 (HKT)</sub>

用大白话把6人要做的任务告诉我吧

---

## Claude  <sub>2026-10-16 16:18 (HKT)</sub>

程序已经能用了，接下来大家主要是**把它变得更好、证明它可靠、把它讲清楚**。

**A：组长**
- 管全局：带大家开会、盯进度。
- 在 GitHub 上建一个共享文件夹，大家的代码都放进去。
- 负责菜单那部分代码。
- 演示视频里讲开头和结尾：老师平时遇到什么麻烦，我们的工具怎么帮忙。并且现场操作程序给大家看。
- 最后把所有东西打包交上去。

**B：管"题目"**
- 给程序加一个新功能：**题目输错了可以改，也可以删**。现在只能加，不能改。
- 准备 20–30 道真实的 9618 真题放进程序，演示时用。
- 演示里用一张幻灯片讲"程序怎么拆成几个模块"。

**C：管"成绩"**
- 给程序加一个新功能：**把 Excel 里全班的成绩一次性导入**，不用一条一条手打。
- 录成绩时可以填日期，比如补录上周的成绩。
- 演示里讲一张幻灯片：程序怎么读文件，用户输错了怎么不崩溃。

**D：管"分析和推荐"**
- 搞懂程序是怎么判断弱项、怎么推荐复习题的：低于 60% 算弱项，越弱推荐越简单的题，优先推荐没做过的题。
- 加一个小功能：看全班时，显示每个 Topic 有几个学生偏弱。
- 演示里讲一张幻灯片解释这套逻辑。

**E：管"测试"**
- 证明程序靠谱：对照规格书的测试清单逐条检查，写成一张表。
- 让 AI 帮忙多想一些测试情况。
- 设置好"自动检查"：每次有人改了代码，GitHub 会自动把测试全跑一遍。
- 演示里讲一张幻灯片：我们怎么测试的。

**F：管"文档和互相检查"**
- B、C、D 加了新功能后，把规格书也跟着更新。
- 组织"互相检查代码"：每次有人改代码，找另一个组员加 AI 一起看一遍，把发现的问题和修改过程记下来。
- 写一段对比：随口让 AI 写（T1）和先写清楚要求再让 AI 写（T2），结果差在哪。
- 演示里讲方法部分，再加一张幻灯片讲文档和代码检查。

**所有人都要做的：**
- 写一份自己的个人报告，至少 600 字，写清楚自己做了什么、遇到什么困难、学到什么。
- 在演示视频里出镜讲自己那部分。
