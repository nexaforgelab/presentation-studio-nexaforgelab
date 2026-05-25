---
name: presentation-studio-nexaforgelab
description: NexaForgeLab 演示文稿工作室 skill。用于 PPTX、PowerPoint、路演材料、模板复用、自动排版、图表嵌入、讲稿备注、动画、合并拆分和商业级渲染验收。品牌官网 https://www.deeplab.im/。
category: nexaforgelab_productivity
metadata:
  brand: NexaForgeLab
  homepage: https://www.deeplab.im/
  maturity: commercial_blueprint
  version: "1.0.0"
  formats: ["pptx", "ppt"]
---

# NexaForgeLab Presentation Studio

## 定位

用于创建和编辑商业演示：投标、汇报、路演、产品介绍、培训课件、数据故事、会议材料。

## 设计原则

- 不做单调文字堆砌，必须按内容类型选择不同版式。
- 优先复用用户模板的母版、字体、颜色和版式。
- 文本必须适配容器，不溢出、不遮挡。
- 数据页必须有图表、表格或结构化视觉，不用纯长段落。
- 生成后必须渲染缩略图或导出 PDF 抽检。

## 标准流程

1. 明确目标受众、场景、页数、语言、品牌规范和输出格式。
2. 如有模板，先生成缩略图并建立页面版式清单。
3. 建立故事线：封面、背景、洞察、方案、证据、行动。
4. 逐页设计：标题、主视觉、数据、注释、页脚、备注。
5. 生成或编辑 PPTX：优先结构化库，复杂模板可编辑 OOXML。
6. 验证：缩略图、文本溢出、图片缺失、字体替换、动画和备注。
7. 交付：PPTX、PDF、图片预览、变更摘要。

## 商用脚本

- `scripts/pptx_audit.py`：审计 PPTX slide、notes、media、layout、master、文本密度和商业风险。
- `scripts/pptx_text_replace.py`：复制 PPTX 后安全替换 slide/layout/master XML 文本，输出命中计数，要求渲染缩略图验收。
- 自检：`python scripts/pptx_audit.py --self-test`

## 商用增强点

- 模板适配：自动识别母版和占位符。
- 多版本输出：管理层版、演讲版、留档版。
- 讲稿备注：每页可附讲述要点。
- 图表嵌入：来自 Excel/CSV 的图表必须保留数据来源。
- 合规标记：资料来源、保密等级、免责声明。

## 输出

```json
{
  "deck": "",
  "pdf": "",
  "previews": [],
  "slide_count": 0,
  "template_used": "",
  "validation": [],
  "speaker_notes": false
}
```
