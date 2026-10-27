# B：用 opencode 做题库

题库的大部分工作交给 opencode 做：读真题、写概括、分 Topic、定难度。**你负责指挥 AI 和检查结果**，Gloria最后把关 Topic 和难度。

整个过程大约 1–2 小时。

---

## 0. 准备（5 分钟）

1. **资料**：Gloria 会发给你"B用到的题库"文件夹，里面有：
   - `past paper/`：2023、2024、2025 年 June Paper 1 真题（3 个 PDF）
   - `mark scheme/`：对应的评分标准（3 个 PDF）
   - `international-gcse-in-Computer-Science-Specification.pdf`：考试大纲，里面有 Topic 名称
2. **放在哪里**：把这个文件夹放在 ExamPilot 项目文件夹**外面**，比如桌面。
   ⚠️ 真题有版权，**不要放进项目文件夹，也不要上传到 GitHub。**
3. **开新分支**：在 ExamPilot 项目文件夹里打开终端，输入：
   ```
   git switch main
   git pull
   git switch -c feature/question-bank
   ```
4. **在项目文件夹里启动 opencode。**

⚠️ **API key 安全**：API key 只放在 opencode 自己的设置里。不要写进项目里的任何文件，不要贴到聊天里，也不要截图发群。

---

## 1. 让 AI 找出 Topic 名称

把下面这段发给 opencode（路径换成你电脑上的实际路径）：

```
Read the Edexcel International GCSE Computer Science (4CP0) specification at:
<path to>/B用到的题库/international-gcse-in-Computer-Science-Specification.pdf

List the main topics of the specification (the top-level topic names only, about 6 of them).
Give me the exact names as written in the specification. Do not change any files yet.
```

把 AI 给出的 Topic 列表**发给 Gloria 确认**。后面所有题都只能用这几个名字，写法要完全一致。

> 如果 opencode 说读不了 PDF：让它写一个**临时**脚本把 PDF 转成文字（可以用 `pypdf`），脚本和文字文件都放在项目文件夹外面，不要加进项目。

---

## 2. 让 AI 生成题库

```
Read these Edexcel IGCSE Computer Science Paper 1 question papers and their mark schemes:
- <path to>/B用到的题库/past paper/4cp0-01-que-20230527.pdf  (June 2023)
- <path to>/B用到的题库/past paper/4cp0-01-que-20240524.pdf  (June 2024)
- <path to>/B用到的题库/past paper/4cp0-01-que-20250510.pdf  (June 2025)
- <path to>/B用到的题库/mark scheme/4cp0-01-rms-20230824.pdf
- <path to>/B用到的题库/mark scheme/4cp0-01-rms-20240822.pdf
- <path to>/B用到的题库/mark scheme/4cp0-01-rms-20250821.pdf

Choose 24 question parts (8 from each year) and write them to data/questions.json
in this project. Rules:

1. The file must be a JSON list. Each item has exactly these fields:
   "question_id", "question_text", "paper_id", "topic", "max_marks", "difficulty"
2. question_id: 4CP0_01_Jun23_Q3b style (year and question part). Must be unique.
3. paper_id: "4CP0/01 June 2023" style.
4. topic: ONLY one of these names, spelled exactly like this: <paste the confirmed topic list>
5. question_text: ONE short sentence in your own words summarising the task
   (for example "Convert an 8-bit binary number to denary."). Do NOT copy the
   original question text - the papers are copyrighted.
6. max_marks: the whole number of marks for that part, taken from the mark scheme.
7. difficulty: "Easy", "Medium" or "Hard", using this rule:
   - Easy: 1-2 marks, recall a fact or definition
   - Medium: 3-4 marks, explain, describe or apply
   - Hard: 5 or more marks, or extended writing, algorithms, or multi-step problems
8. Cover every topic, and give each topic at least one Easy, one Medium and one Hard
   question if the papers allow it.

Do not change any other file in the project.
Afterwards, show me a table: question_id, topic, max_marks, difficulty, and a short
reason for the difficulty.
```

---

## 3. 检查（这一步最重要）

1. **自动检查**：把这段发给 opencode：
   ```
   Check data/questions.json: valid JSON, every item has the 6 fields, no duplicate
   question_id, max_marks is a whole number >= 1, difficulty is Easy/Medium/Hard,
   topic is one of the confirmed names. Then run: python -m unittest discover tests
   Report any problems, but do not change other files.
   ```
2. **在程序里看一遍**：运行 `python main.py`，选 `2. View the question bank`。
   - 如果开头出现 `Warning: ... incomplete record(s)`，说明有题格式不对，让 AI 修。
   - 再选 `3. Search questions` 按 Topic 搜一下，看每个 Topic 是否都有题。
3. **随机抽查 5 道题**：打开真题 PDF，对照这 5 题的分值和概括有没有写错。AI 可能会读错分值或编造内容，**一定要自己抽查**。
4. **发给 Gloria 把关**：把第 2 步 AI 给出的那张表发给 Gloria，请她确认 Topic 分得对不对、难度合不合理。按她的意见让 AI 修改。

---

## 4. 提交

```
git add data/questions.json
git commit -m "Add 4CP0 demo question bank (June 2023-2025 Paper 1)"
git push -u origin feature/question-bank
```

然后在 GitHub 上开 PR，模板里的 **AI use** 一栏这样写就行：

- **Tool used:** opencode（写上你用的模型名）
- **What I used it for:** 读真题和评分标准，生成题目概括、Topic 和难度
- **AI code review / checks:** AI 自动检查的结果
- **What I changed:** 抽查时发现的错误，以及 Gloria 让你修改的地方

⚠️ 提交前用 `git status` 看一眼，确认**只有** `data/questions.json`，没有 PDF 或临时文字文件。

---

## 写个人报告时的素材

这次你的贡献是：**设计给 AI 的指令（Topic 必须统一、难度规则、版权要求），检查 AI 的输出，发现并修正错误，再请老师审核。** 把你抽查时发现的 AI 错误记下来，这正是报告里"遇到的困难"和"学到的东西"。
