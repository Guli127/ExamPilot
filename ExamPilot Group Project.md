**EXAMPILOT**

Product Definition & Core Workflow

**A lightweight exam practice management tool for A-Level teachers**

Current implementation: Python command-line program (CLI)

|  |
| --- |
| **One-sentence definition**  For A-Level teachers who need a simple way to manage exam questions and understand student performance, ExamPilot is a lightweight exam practice management tool that connects the question bank, results, topic analysis, and targeted revision workflow in one place. Unlike generic spreadsheets or separate folders of past papers, we connect what students got wrong with the questions available for revision, so teachers can move more directly from results to action. |

# 1. ExamPilot 是什么？

**ExamPilot 是一个给老师使用的考试题目和学生成绩管理工具。**

它用 Python 做成，目前是一个**命令行程序（CLI）**，主要帮助老师管理题库、记录学生做题成绩，并根据成绩发现学生比较弱的 Topic，再安排复习和练习。

# 2. 它解决什么问题？

现实中，老师可能会把这些信息分散在不同地方：

* past paper 题目放在不同文件夹；
* 学生成绩放在 Excel；
* 不同 Topic 的表现需要自己计算；
* 哪些学生在哪些 Topic 上比较弱，需要老师自己判断；
* 练习题还要自己一题一题找。

**ExamPilot 想把这些比较零散的事情放到一个小工具里。**

简单来说，它希望帮助老师减少：

|  |
| --- |
| **找题 + 记成绩 + 分析成绩 + 找弱项 + 安排练习** |

# 3. 核心功能

ExamPilot 目前主要有 6 个功能：

|  |  |  |
| --- | --- | --- |
| **功能** | **作用** | **简单理解** |
| **1. Question Bank** | 添加和保存考试题目 | 把 past paper 题目集中管理。 |
| **2. Search Questions** | 按照 Topic、Difficulty 找题 | 更快找到需要的题目。 |
| **3. Record Results** | 记录学生某道题得了多少分 | 建立学生做题记录。 |
| **4. Analyse Performance** | 计算学生每个 Topic 的表现 | 看到学生在不同 Topic 上的表现 |
| **5. Generate Revision Plan** | 找出低于 60% 的弱项，并建议优先复习什么 | 把成绩分析转成复习重点。 |
| **6. Generate Practice Set** | 根据 Topic、难度和题目数量，自动挑出一组练习题。 | 更快地找到需要练习的题目。 |

# 4. 最后呈现出来是什么样？

**它不是一个很漂亮的网站，也不是一个 AI 聊天机器人。**

现在它就是一个**简单的 Terminal / Command Line Tool**。

========== ExamPilot ==========

1. Add an exam question
2. View question bank
3. Search questions
4. Record a student result
5. Analyse performance
6. Generate a revision plan
7. Generate a practice set
0. Exit

Choose an option:

## Example: Analyse Performance

Student: S001

Topic Score Percentage
------------------------------------------------
Arrays 6/10 60%
Networks 4/10 40%
Databases 8/10 80%

Weak Topics:
- Networks (40%)

## Example: Generate Revision Plan

Revision Plan for S001

1. Networks
 Performance: 40%
 Suggested Difficulty: Easy

 Practice:
 - Q12
 - Q18
 - Q23

# 5. ExamPilot 的核心逻辑

**Question Bank → Student Practice → Record Results → Analyse Topics → Identify Weak Areas → Recommend Revision & Practice**

|  |  |  |  |  |  |
| --- | --- | --- | --- | --- | --- |
| **①**  **题库**  Question Bank | **②**  **做题**  Student Practice | **③**  **记录**  Record Results | **④**  **分析**  Topic Analysis | **⑤**  **找弱项**  Weak Areas | **⑥**  **复习练习**  Revision & Practice |

**这条链路是 ExamPilot 最核心的价值：**

它不只是“存题目”或者“记分数”，而是把考试数据连接起来，让老师能够从学生表现直接走到下一步的复习和练习。

# 6. 当前产品定位

* 目标用户：A-Level teachers
* 核心场景：past papers、exam practice、student result tracking、topic-level revision
* 产品形态：Python CLI / Terminal Tool
* 核心方向：从“题目与成绩管理”连接到“表现分析与针对性练习”
* 当前重点：先把核心工作流做通，而不是一开始做成完整的学习平台。

**ExamPilot = a focused tool that helps teachers turn student question-level results into clear topic-level weaknesses, revision priorities, and targeted practice.**