![smol-course 课程封面](./banner.png)

# a smol course

这门实践课教你通过 Alignment（对齐）让 Language Model（语言模型）适应具体的应用场景。大多数本地计算机都能运行课程示例，GPU 要求较低，也无须付费服务，适合入门。课程围绕 [SmolLM3](https://huggingface.co/blog/smollm3) 和 [SmolVLM2](https://huggingface.co/blog/smolvlm2) 展开，你学到的方法也适用于更大的模型，以及其他小型 LLM（大语言模型）和 VLM（视觉语言模型）。

<div style="background: linear-gradient(to right, #e0f7fa, #e1bee7, orange); padding: 20px; border-radius: 5px; margin-bottom: 20px; color: purple;">
    <h2>smol course v2 已上线！</h2>
    <p>这门课程开放协作，并采用同行评审。想参与课程建设，可以<strong>提交 Pull Request（拉取请求）</strong>，请大家审阅你的工作。参与步骤如下：</p>
    <ol>
        <li>关注 <a href="https://huggingface.co/smol-course">Hugging Face Hub 上的课程组织</a></li>
        <li>阅读和修改教材，完成练习，添加自己的示例。</li>
        <li>向 Leaderboard（排行榜）提交模型</li>
        <li>挑战更高的排名</li>
    </ol>
    <p>你可以借此巩固所学，也能和其他人一起持续改进这门课程。</p>
</div>


<a href="http://hf.co/join/discord">
<img src="https://img.shields.io/badge/Discord-7289DA?&logo=discord&logoColor=white"/>
</a>




## 后续安排

课程即将在 Hugging Face Learn 重新发布，敬请关注。

## 课程大纲

课程通过动手实践介绍如何使用小型 Language Model，涵盖从初次训练到生产部署的全过程。

| # | 主题 | 内容 | 发布时间 |
| - | ----- | ----------- | -------- |
| 1 | Instruction Tuning | Supervised Fine-Tuning、Chat Templates 和 Instruction Following | ✅ |
| 2 | Evaluation | Benchmarks（基准评测）和面向特定领域的自定义 Evaluation（评估） | ✅ |
| 3 | Preference Alignment | 使用 DPO（Direct Preference Optimization，直接偏好优化）等算法让模型与人类偏好对齐。 | ✅ |
| 4 | Vision Language Models | 调整和使用 Multimodal Models（多模态模型） | ✅ |
| 5 | Reinforcement Learning | 使用 Reinforcement Learning 中的 Policy（策略）优化模型。 | 2025 年 10 月 |
| 6 | Synthetic Data | 为特定领域生成 Synthetic Datasets（合成数据集） | 2025 年 11 月 |
| 7 | 颁奖典礼 | 展示项目，共同庆祝结业 | 2025 年 12 月 |


## 为什么选择 Small Language Models？

Large Language Models（大语言模型）的能力出色，但通常需要大量计算资源，且对任务范围明确的应用来说，其能力可能超出实际需求。Small Language Models（小型语言模型）在特定领域的应用中有以下优势：

- **效率**：训练和部署所需的计算资源显著减少
- **定制**：更容易通过 Fine-Tuning 适应特定领域
- **可控性**：更容易理解和控制模型行为
- **成本**：训练和 Inference（推理）的运行成本更低
- **隐私**：可以在本地运行，数据无须发送到外部 API
- **环保**：提高资源利用率，减少碳足迹
- **便于学术研究**：研究者可以在较少的资源和组织条件限制下，开始探索前沿 LLM 技术

## 预备知识

开始前，你需要：
- 了解 Machine Learning（机器学习）和 Natural Language Processing（自然语言处理）基础。
- 熟悉 Python、PyTorch 和 `transformers` 库。
- 能够使用一个预训练 Language Model 和一个带标注的 Dataset。

## 课程 v1

第一版课程使用 GitHub Markdown 和 Jupyter notebooks，内容保存在 [v1](./v1) 目录中。
