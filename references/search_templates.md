# 搜索提示词与API查询模板

为提高PubMed/CrossRef检索效率，预设标准化的搜索提示词和API调用模板。
按Agent角色分工，每个Agent使用其专属的数据源和搜索策略。

---

## 一、PubMed E-utilities API（Agent-PubMed 首选）

### 速率限制

- PubMed E-utilities限制：3次请求/秒（不加API Key时）
- 建议：每次请求间隔≥0.5秒
- 如遇到429错误，暂停10秒后重试

### 步骤1：搜索获取PMID

```
WebFetch: https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&term=作者姓+标题关键词&retmode=json&retmax=3
```

**示例**：
```
WebFetch: https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&term=Hsu+proteinuria+AKI&retmode=json&retmax=3
```

**参数说明**：
- `term`: 搜索词，用+连接
- `retmode`: 返回格式（json推荐）
- `retmax`: 返回最大条数（建议3-5条）

### 步骤2：用PMID获取完整元数据

```
WebFetch: https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id=PMID&retmode=xml
```

**示例**：
```
WebFetch: https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id=31985750&retmode=xml
```

**返回的XML中需提取的字段**：
- `<ArticleTitle>` — 标题
- `<AuthorList>/<Author>/<LastName>` + `<Initials>` — 作者
- `<Journal>/<ISOAbbreviation>` — NLM期刊缩写
- `<PubDate>/<Year>` — 年份
- `<Volume>` — 卷
- `<Issue>` — 期
- `<MedlinePgn>` — 页码
- `<ArticleId IdType="doi">` — DOI
- `<PMID>` — PMID

### 步骤3：批量获取（多PMID）

```
WebFetch: https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id=PMID1,PMID2,PMID3&retmode=xml
```

### 步骤4：高级搜索（按期刊+年份筛选）

```
WebFetch: https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&term=作者姓[Author]+AND+期刊缩写[Journal]&retmode=json&retmax=5
```

**示例**：
```
WebFetch: https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&term=Hsu[Author]+AND+JAMA+Intern+Med[Journal]&retmode=json&retmax=5
```

---

## 二、PubMed网页搜索（Agent-PubMed 降级方案）

### 按作者+标题关键词搜索（首选）
```
WebSearch: "[作者姓氏] [标题核心词1] [标题核心词2] PubMed"
```
示例：`"Hsu proteinuria CKD progression PubMed"`

### 按完整标题搜索
```
WebSearch: "[完整标题] site:pubmed.ncbi.nlm.nih.gov"
```
示例：`"Post-Acute Kidney Injury Proteinuria and Subsequent Kidney Disease Progression site:pubmed.ncbi.nlm.nih.gov"`

### 按PMID搜索（已知PMID时）
```
WebSearch: "PMID [数字] PubMed"
```
示例：`"PMID 31985750 PubMed"`

### 按DOI搜索（已知DOI时）
```
WebSearch: "[DOI] PubMed"
```
示例：`"10.1001/jamainternmed.2019.6390 PubMed"`

---

## 三、CrossRef API（Agent-CrossRef 首选）

### 礼貌池（Polite Pool）说明

CrossRef API 对带 `User-Agent`（含mailto）的请求提供优先访问，速率限制更宽松。

```
推荐在所有CrossRef API请求中添加HTTP头：
User-Agent: SCI-Reference-Audit/1.0 (mailto:your-email@example.com)
```

使用 `WebFetch` 工具时，CrossRef API会自动处理请求头，无需手动设置。
如遇到 429 Too Many Requests，在请求间增加 1-2 秒延迟。

### 按DOI精确查询（首选）
```
WebFetch: https://api.crossref.org/works/[DOI]
```

**示例**：
```
WebFetch: https://api.crossref.org/works/10.1001/jama.2011.451
```

**返回JSON中需提取的字段**：
- `message.title[0]` — 标题
- `message.author[]` — 作者列表（given + family）
- `message.container-title[0]` — 期刊全称
- `message.short-container-title[0]` — 期刊缩写
- `message.volume` — 卷
- `message.issue` — 期
- `message.page` — 页码
- `message.published.date-parts[0]` — 出版日期 [年, 月, 日]
- `message.DOI` — DOI

### 按标题模糊查询（无DOI时）
```
WebFetch: https://api.crossref.org/works?query=[URL编码标题]&rows=5
```

**示例**：
```
WebFetch: https://api.crossref.org/works?query=Post-Acute+Kidney+Injury+Proteinuria&rows=5
```

### 按标题+作者查询
```
WebFetch: https://api.crossref.org/works?query=[标题]&query.author=[作者姓]&rows=5
```

### 按期刊+卷期页查询（验证卷期页时）
```
WebFetch: https://api.crossref.org/works?query.container-title=[期刊名]&query.bibliographic=[卷期页]&rows=3
```

**示例**：
```
WebFetch: https://api.crossref.org/works?query.container-title=JAMA+Internal+Medicine&query.bibliographic=180(3):402&rows=3
```

---

## 四、Europe PMC搜索（Agent-CrossRef 辅助）

### 按作者+标题搜索
```
WebSearch: "[作者姓氏] [标题关键词] Europe PMC"
```

### 按PMID搜索
```
WebSearch: "[PMID] Europe PMC"
```

### Europe PMC API（结构化）
```
WebFetch: https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=[搜索词]&format=json&pageSize=3
```

**示例**：
```
WebFetch: https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=Hsu+proteinuria+AKI&format=json&pageSize=3
```

**返回JSON中需提取的字段**：
- `resultList.result[0].title` — 标题
- `resultList.result[0].authorString` — 作者（分号分隔的字符串）
- `resultList.result[0].journalTitle` — 期刊全称
- `resultList.result[0].pubYear` — 年份
- `resultList.result[0].journalVolume` — 卷
- `resultList.result[0].issue` — 期
- `resultList.result[0].pageInfo` — 页码
- `resultList.result[0].doi` — DOI
- `resultList.result[0].pmid` — PMID

---

## 五、期刊官网搜索（Agent-Journal 首选）

### 高影响力期刊直接访问
```
# JAMA系列
WebSearch: "site:jamanetwork.com [标题关键词]"

# Lancet系列
WebSearch: "site:thelancet.com [标题关键词]"

# Nature系列
WebSearch: "site:nature.com [标题关键词]"

# Kidney International
WebSearch: "site:kidney-international.org [标题关键词]"

# CJASN / JASN
WebSearch: "site:journals.lww.com [标题关键词]"

# NEJM
WebSearch: "site:nejm.org [标题关键词]"

# BMJ
WebSearch: "site:bmj.com [标题关键词]"
```

### 期刊官网直接访问（通过DOI）
```
WebFetch: https://doi.org/[DOI]
→ 确认返回的页面属于正确的期刊，提取卷期页/出版日期/作者列表
```

---

## 六、Google Scholar搜索（兜底）

### 按完整标题搜索
```
WebSearch: "[完整标题]"
```

### 按作者搜索
```
WebSearch: "author:[姓氏] [标题关键词]"
```

---

## 七、DOI验证模板

### 直接解析DOI
```
WebFetch: https://doi.org/[DOI]
→ 确认返回的论文标题和作者是否与待验证文献一致
```

### CrossRef API查询
```
WebFetch: https://api.crossref.org/works/[DOI]
→ 返回JSON格式的完整元数据
```

---

## 八、中文文献特殊搜索模板

### 中国知网(CNKI)
```
WebSearch: "[标题关键词] site:cnki.net"
```

### 万方数据
```
WebSearch: "[标题关键词] site:wanfangdata.com.cn"
```

### 中华医学会期刊
```
WebSearch: "[标题关键词] site:yiigle.com"
```

### PubMed中的中文文献
```
# 按中文作者拼音搜索
WebSearch: "[作者拼音] [英文标题关键词] PubMed"

# 按期刊筛选
WebSearch: "[标题关键词] Chin Med J PubMed"
```

---

## 九、搜索策略决策树

```
开始审计某条文献
│
├── 有DOI？
│   ├── 是 → CrossRef API验证DOI → 匹配？→ ✅ 完成 / 不匹配→PubMed搜索
│   └── 否 → 继续
│
├── 有PMID？
│   ├── 是 → PubMed E-utilities efetch → 提取完整元数据
│   └── 否 → 继续
│
├── 有作者+标题？
│   ├── 是 → PubMed E-utilities esearch → 获取PMID → efetch
│   └── 否 → 继续
│
├── 仅有标题？
│   ├── 是 → CrossRef API模糊查询 → 确认后提取元数据
│   └── 否 → 继续
│
├── 仅有作者+年份+期刊？
│   ├── 是 → PubMed网页搜索 → 在期刊官网搜索
│   └── 否 → 继续
│
├── PubMed/CrossRef均无结果？
│   ├── 是 → Semantic Scholar API搜索 → 有结果？→提取元数据
│   └── 否 → 继续
│
└── 信息极少（D级）
    ├── Google Scholar兜底搜索
    ├── 如仍无结果 → 标记"Cannot Verify"
    └── 如多源无结果 → 执行AI伪造特征检查
```

---

## 十、多Agent搜索策略矩阵

### Agent-PubMed 的搜索路径

```
Agent-PubMed 对每条文献的搜索顺序：

1. PubMed E-utilities esearch（按作者+标题关键词）
   ├── 有结果 → efetch 获取完整元数据
   └── 无结果 → 继续

2. PubMed E-utilities esearch（按标题关键词，去掉作者）
   ├── 有结果 → 逐条比对标题确认
   └── 无结果 → 继续

3. PubMed网页搜索（WebSearch）
   ├── 有结果 → 提取元数据
   └── 无结果 → 标记"PubMed无记录"
```

### Agent-CrossRef 的搜索路径

```
Agent-CrossRef 对每条文献的搜索顺序：

1. CrossRef API（按DOI精确查询，如有DOI）
   ├── 有结果 → 提取元数据，确认DOI匹配
   └── 无结果/不匹配 → 继续

2. CrossRef API（按标题模糊查询）
   ├── 有结果 → 逐条比对标题确认
   └── 无结果 → 继续

3. Europe PMC API
   ├── 有结果 → 提取元数据
   └── 无结果 → 标记"CrossRef/EuropePMC无记录"
```

### Agent-Journal 的搜索路径（高风险文献专用）

```
Agent-Journal 对高风险文献的搜索顺序：

1. 通过DOI解析到期刊官网
   ├── 成功 → 提取页面上的卷期页/出版日期/作者
   └── 失败 → 继续

2. 期刊官网搜索（site:期刊域名 标题关键词）
   ├── 有结果 → 提取元数据
   └── 无结果 → 继续

3. Google Scholar搜索
   ├── 有结果 → 提取元数据
   └── 无结果 → 标记"期刊官网/Google Scholar无记录"
```

### 多Agent结果汇总规则

```
汇总对照表构建：

对每条文献的每个字段：
├── Agent-PubMed有值 + Agent-CrossRef有值
│   ├── 值一致 → 置信度B（双源确认）
│   └── 值不一致 → 进入Agent-Referee仲裁
├── Agent-PubMed有值 + Agent-CrossRef无值
│   └── 置信度C（单源确认），需第二轮交叉验证
├── Agent-PubMed无值 + Agent-CrossRef有值
│   └── 置信度C（单源确认），需第二轮交叉验证
└── 两个Agent均无值
    └── 进入AI伪造检测流程
```

---

## 十一、Semantic Scholar API（补充数据源）

### 按论文ID查询（DOI/PMID/S2PaperId）

```
WebFetch: https://api.semanticscholar.org/graph/v1/paper/DOI:[DOI]?fields=title,authors,year,venue,externalIds,journal,publicationVenue
```

**示例**：
```
WebFetch: https://api.semanticscholar.org/graph/v1/paper/DOI:10.1001/jama.2011.451?fields=title,authors,year,venue,externalIds,journal,publicationVenue
```

### 按标题模糊搜索

```
WebFetch: https://api.semanticscholar.org/graph/v1/paper/search?query=[URL编码标题]&limit=5&fields=title,authors,year,venue,externalIds,journal
```

**示例**：
```
WebFetch: https://api.semanticscholar.org/graph/v1/paper/search?query=Post-Acute+Kidney+Injury+Proteinuria&limit=5&fields=title,authors,year,venue,externalIds,journal
```

### 按作者搜索

```
WebFetch: https://api.semanticscholar.org/graph/v1/author/search?query=[作者姓名]&limit=3
```

**返回JSON中需提取的字段**：
- `paper.title` — 标题
- `paper.authors[].name` — 作者全名
- `paper.year` — 年份
- `paper.venue` — 发表场所（可能是期刊全称）
- `paper.journal` — 期刊详细对象（含volume/issue/pages）
- `paper.externalIds.Doi` — DOI
- `paper.externalIds.PubMed` — PMID

### 适用场景

| 场景 | 适用性 |
|------|--------|
| PubMed/CrossRef均无结果 | ⭐⭐⭐ 适合（CS/AI类文献覆盖好） |
| AI/机器学习论文 | ⭐⭐⭐ 首选 |
| 传统生物医学论文 | ⭐⭐ 补充（PubMed仍为首选） |
| 引用量/影响力验证 | ⭐⭐⭐ 独有能力（可查引用数，辅助判断假文献） |

### 速率限制

- 无API密钥：每5分钟100次请求（约0.3次/秒）
- 有API密钥：1次/秒
- 推荐间隔：无密钥时2秒/请求，有密钥时1秒/请求
