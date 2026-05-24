# 引用格式详细规范

Vancouver/AMA引用格式的完整规范，供审计时参照。

---

## Vancouver/AMA格式规范

```
作者列表. 标题. 期刊缩写. 年份;卷(期):起页-止页. doi: 10.xxxx/xxxxx.
```

---

## 作者格式

- 姓在前+名缩写无句点：`Smith JD`（非Smith J.D.）
- ≤6位作者：全部列出
- \>6位作者：列前6位+et al.
- 团体作者保留原样：`KDIGO AKI Work Group`
- 含中间名的作者：保留中间名首字母 `Karway GK`（非Karway G）
- 共同第一作者：按PubMed列出的顺序，不做特殊标注

### 作者缩写判定流程

```
原文作者缩写 vs PubMed缩写
├── 完全一致 → ✅正确
├── 原文多一个字母 → 检查是否为中间名首字母
│   ├── 是中间名 → ✅原文正确
│   └── 不是中间名 → ❌原文错误
├── 原文少一个字母 → 可能是省略中间名（Vancouver允许）
│   └── 标记"不一致但不视为错误"
└── 其他差异 → 需进一步核实
```

---

## 期刊缩写

- 必须使用NLM标准缩写（https://www.ncbi.nlm.nih.gov/nlmcatalog/journals）
- 常见缩写速查：参见 `journal_abbreviations.md`
- 缩写规则：去掉冠词（The/A/An），保留实词首音节
- NLM缩写不加句点：如"Kidney Int"而非"Kidney Int."
- 单字词不缩写：如Nature、Circulation、Cureus
- 不确定时查NLM Catalog

---

## DOI格式

- 格式：`doi: 10.xxxx/xxxxx`
- ❌ 错误：`DOI: 10.xxxx/xxxxx`
- ❌ 错误：`https://doi.org/10.xxxx/xxxxx`
- ✅ 正确：`doi: 10.xxxx/xxxxx`

---

## 卷期页格式

- `年份;卷(期):起页-止页`
- 示例：`2023;180(3):402-410`
- 增刊：`2023;14(Suppl 2):S148-S153`
- 文章编号（无页码）：`2023;10(1):1` 或 `2023;26:599`
- 电子优先发表（无卷期）：`2023. doi: 10.xxxx/xxxxx. Epub ahead of print.`

---

## 特殊类型引用格式

### 临床指南
```
[1] Author Group. Guideline title. Journal. Year;Vol(Issue):Pages. doi: 10.xxxx/xxxxx.
```
注意：团体作者（如KDIGO Work Group）作为整体引用，不拆分个人作者

### 数据集
```
[2] Author1 AB, Author2 CD. Dataset title. Data Source. Year;Version. doi/URL.
```

### 预印本
```
[3] Author1 AB, Author2 CD. Title. Preprint server. Year. doi: 10.xxxx/xxxxx.
```
注意：预印本需标注 `[preprint]` 或在期刊名后注明 `[Epub ahead of print]`

### 中文文献
```
[4] Zhang L, Wang H, Zhao M. Title in English. Chin Med J (Engl). Year;Vol(Issue):Pages. doi: 10.xxxx/xxxxx.
```
注意：中文期刊使用拼音作者名+英文标题

---

## 姐妹刊混淆警示

| 期刊A | 期刊B | 区别 |
|-------|-------|------|
| JAMA | JAMA Internal Medicine | 不同的独立期刊 |
| JAMA Network Open | JAMA Internal Medicine | 不同的独立期刊 |
| Kidney International | Kidney International Reports | KI是旗舰刊，KIR是开放获取刊 |
| Nature | Nature Communications | Nature=旗舰刊，Nat Commun=开放获取刊 |
| Lancet | Lancet Digital Health | 不同的独立期刊 |

验证期刊时必须核对ISSN，不能仅凭"名称相似"判断。
