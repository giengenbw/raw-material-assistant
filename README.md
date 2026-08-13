# Raw Material Price Intelligence & Supplier Negotiation Assistant

中文名称：**原材料价格分析与供应商降价谈判助手**

这是一个面向采购人员的 Python 应用，用于获取和分析金属、塑料相关期货或市场指标，评估原材料价格变化对供应商零件价格的潜在影响，并生成德语或英语供应商价格审查邮件草稿。

项目默认使用 **AKShare** 获取期货数据，同时支持导入用户自己的 CSV 或 Excel 数据。系统不会自动发送邮件，不会执行交易，也不会把市场价格变化直接等同于供应商的实际采购成本。

---

## 1. 项目能够做什么

本项目支持以下核心功能：

- 通过 AKShare 发现可用的期货品种和合约信息
- 通过 AKShare 获取已验证合约或连续合约的历史价格
- 导入采购人员自己的 CSV 或 Excel 市场数据
- 清洗重复记录、无效日期和异常价格
- 统一日期、币种、单位和数据来源字段
- 计算 5、20、60、120、250 个交易日移动平均线
- 计算最近 1、3、6、12 个月和年初至今变化率
- 计算近期高点、低点、高低点距离和波动率
- 判断价格处于上涨、下跌或稳定趋势
- 通过材料成本占比法估算零件价格影响
- 通过材料重量法估算每件材料节省
- 输出保守、基准和进取三档谈判目标
- 生成合作型、数据型和坚定型德语或英语邮件
- 在证据不足时自动生成 Open-Book Cost Review 邮件
- 生成 Plotly 价格趋势图和涨跌幅图
- 导出包含多个工作表的 Excel 报告
- 通过 Streamlit 提供图形化操作界面
- 通过命令行执行配置检查、品种发现、行情下载和分析

---

## 2. 重要免责声明

在使用项目之前，请理解以下限制：

1. 期货价格或市场指数不等于供应商的实际采购成本。
2. 供应商成本还可能受到材料牌号、采购时间、库存、套期保值、汇率、加工费、能源、人工、物流和利润等因素影响。
3. 项目输出仅用于采购谈判准备，不是审计结论、合同价格结论或法律意见。
4. 项目不会自动发送供应商邮件。所有邮件必须由采购人员审核后手动发送。
5. 项目不执行自动交易、投资交易或金融决策。
6. AKShare 是数据接口工具。正式使用数据前，应核对接口对应的原始来源、合约、单位、币种和许可条件。
7. 如果没有真实数据，系统不会自动生成看似真实的行情数据。
8. 即使启用 `DEMO_MODE=true`，模拟数据也必须明确标记为“模拟数据 / DEMO DATA”。

---

## 3. 项目目录

```text
raw-material-assistant/
├── README.md
├── pyproject.toml
├── requirements.txt
├── .env.example
├── .gitignore
├── config/
│   ├── materials.yaml
│   ├── suppliers.yaml.example
│   └── settings.yaml
├── data/
│   ├── raw/
│   ├── processed/
│   └── exports/
├── src/
│   └── raw_material_assistant/
│       ├── __init__.py
│       ├── main.py
│       ├── config.py
│       ├── models.py
│       ├── logging_config.py
│       ├── data_sources/
│       │   ├── base.py
│       │   ├── akshare_source.py
│       │   ├── csv_source.py
│       │   └── fallback_source.py
│       ├── services/
│       │   ├── price_service.py
│       │   ├── normalization_service.py
│       │   ├── continuous_contract_service.py
│       │   ├── trend_service.py
│       │   ├── cost_model_service.py
│       │   ├── negotiation_service.py
│       │   └── email_service.py
│       ├── repositories/
│       │   ├── database.py
│       │   └── price_repository.py
│       ├── reports/
│       │   ├── charts.py
│       │   ├── excel_report.py
│       │   └── summary_report.py
│       ├── templates/
│       │   ├── email_de_cooperative.txt.j2
│       │   ├── email_de_data_driven.txt.j2
│       │   ├── email_de_firm.txt.j2
│       │   ├── email_de_open_book.txt.j2
│       │   ├── email_en_cooperative.txt.j2
│       │   ├── email_en_data_driven.txt.j2
│       │   ├── email_en_firm.txt.j2
│       │   └── email_en_open_book.txt.j2
│       └── ui/
│           └── streamlit_app.py
└── tests/
```

主要目录用途：

- `config/`：材料、供应商和阈值配置
- `data/raw/`：原始下载或导入的数据
- `data/processed/`：清洗后的数据
- `data/exports/`：Excel 等导出结果
- `src/raw_material_assistant/`：应用源代码
- `tests/`：自动化测试

---

## 4. 系统要求

推荐环境：

- Python 3.11 或更高版本
- Windows 10/11、macOS 或 Linux
- 可以访问 AKShare 所依赖的公开数据页面
- 推荐至少 4 GB 内存

查看 Python 版本：

```bash
python --version
```

或者：

```bash
python3 --version
```

如果显示的版本低于 Python 3.11，请先安装 Python 3.11 或更高版本。

---

## 5. 安装项目

### 5.1 解压并进入项目目录

```bash
unzip raw-material-assistant-akshare.zip
cd raw-material-assistant
```

Windows 用户也可以在文件资源管理器中解压，然后使用 PowerShell 进入目录：

```powershell
cd C:\Path\To\raw-material-assistant
```

### 5.2 创建虚拟环境

Linux 或 macOS：

```bash
python3.11 -m venv .venv
source .venv/bin/activate
```

Windows PowerShell：

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Windows CMD：

```cmd
py -3.11 -m venv .venv
.venv\Scripts\activate.bat
```

激活成功后，终端开头通常会出现：

```text
(.venv)
```

### 5.3 安装依赖

推荐以可编辑方式安装项目和开发依赖：

```bash
python -m pip install --upgrade pip
pip install -e ".[dev]"
```

如果只想安装运行依赖：

```bash
pip install -r requirements.txt
```

检查 AKShare 是否安装成功：

```bash
python -c "import akshare as ak; print(ak.__version__)"
```

检查 Streamlit 是否安装成功：

```bash
streamlit version
```

---

## 6. 环境变量配置

复制环境变量模板：

Linux 或 macOS：

```bash
cp .env.example .env
```

Windows PowerShell：

```powershell
Copy-Item .env.example .env
```

默认 `.env` 内容：

```dotenv
DATABASE_URL=sqlite:///data/raw_material_assistant.db
DEFAULT_CURRENCY=EUR
DEFAULT_LANGUAGE=de
DEMO_MODE=false
LOG_LEVEL=INFO
CACHE_TTL_HOURS=12
```

参数说明：

- `DATABASE_URL`：数据库连接地址，默认使用 SQLite
- `DEFAULT_CURRENCY`：默认目标币种
- `DEFAULT_LANGUAGE`：默认邮件语言
- `DEMO_MODE`：是否允许使用明确标记的演示数据
- `LOG_LEVEL`：日志级别
- `CACHE_TTL_HOURS`：缓存有效时间

AKShare 数据源通常不需要 Token，因此项目不再要求 `TUSHARE_TOKEN`。

不要把 `.env` 文件提交到 Git 仓库。

---

## 7. 第一次运行

### 7.1 检查项目配置

在项目根目录运行：

```bash
python -m raw_material_assistant.main check-config
```

正常情况下会看到类似结果：

```json
{
  "settings_ok": true,
  "materials": 10,
  "data_source": "akshare",
  "demo_mode": false
}
```

这表示：

- 配置文件可以读取
- 已配置 10 种初始材料
- 默认数据源是 AKShare
- 当前没有启用演示模式

### 7.2 运行测试

```bash
pytest
```

生成测试覆盖率：

```bash
pytest --cov=raw_material_assistant --cov-report=term-missing
```

检查 Python 文件是否可以编译：

```bash
python -m compileall -q src
```

运行 Ruff：

```bash
ruff check src tests
```

---

## 8. AKShare 品种发现

在下载行情前，应先发现和核对 AKShare 当前提供的品种信息：

```bash
python -m raw_material_assistant.main discover-instruments
```

该命令调用 AKShare 的期货规则接口，并显示当前可发现的交易所和期货品种。

注意：

- 品种根代码不一定等于历史行情接口接受的合约代码。
- `CU`、`cu`、`CU0` 或具体月份合约可能代表不同含义。
- 不要只凭经验填写代码。
- 应先查看 AKShare 文档和发现结果，再测试具体代码。
- 正式分析前应确认是单一到期合约、主力合约还是连续合约。

AKShare 期货文档：

```text
https://akshare.akfamily.xyz/data/futures/futures.html
```

项目的数据源实现优先尝试：

```text
futures_main_sina
```

如果该接口没有返回数据，则尝试：

```text
futures_zh_daily_sina
```

如果两个接口都不可用，系统会明确报告错误，不会生成虚假行情。

---

## 9. 材料配置

材料配置文件位于：

```text
config/materials.yaml
```

初始包含：

### 金属

- copper
- aluminium
- steel
- stainless_steel
- nickel
- zinc

### 塑料

- polypropylene
- polyethylene
- pvc
- abs

示例配置：

```yaml
materials:
  copper:
    names:
      zh: "铜"
      en: "Copper"
      de: "Kupfer"
    category: metal
    source: akshare
    instrument_code: null
    exchange: null
    currency: null
    unit: null
    is_direct_indicator: false
    proxy_indicators: []
    default_raw_material_share: 0.45
    default_pass_through_factor: 0.75
    update_frequency: daily
    source_note: "Run discover-instruments and test an exact AKShare contract/continuous symbol; no historical symbol is pre-guessed."
```

完成品种发现和接口测试后，可填写经过验证的代码：

```yaml
instrument_code: "经过实际测试的 AKShare 代码"
exchange: "实际交易所"
currency: "实际报价币种"
unit: "实际报价单位"
is_direct_indicator: true
```

只有当指标与目标材料直接对应时，才设置：

```yaml
is_direct_indicator: true
```

如果使用上游原料或相近品种，应设置为代理指标：

```yaml
is_direct_indicator: false
proxy_indicators:
  - "经过验证的代理指标"
```

ABS 通常需要特别谨慎。若没有可靠的 ABS 直接价格，可以配置经过验证的上游指标，但报告中必须说明它是代理指标，而不是 ABS 的直接市场价格。

---

## 10. 通过命令行下载 AKShare 行情

使用经过验证的 AKShare 合约或连续合约代码：

```bash
python -m raw_material_assistant.main fetch-prices \
  --instrument VERIFIED_AKSHARE_SYMBOL
```

Windows PowerShell 可以写成一行：

```powershell
python -m raw_material_assistant.main fetch-prices --instrument VERIFIED_AKSHARE_SYMBOL
```

默认下载约 400 个自然日范围内的数据，并保存到：

```text
data/raw/VERIFIED_AKSHARE_SYMBOL.csv
```

指定下载天数：

```bash
python -m raw_material_assistant.main fetch-prices \
  --instrument VERIFIED_AKSHARE_SYMBOL \
  --days 800
```

下载后应检查 CSV 中是否包含：

```text
trade_date
open
high
low
close
volume
source
instrument_code
fetched_at
is_continuous_contract
```

某些接口可能没有结算价或持仓量。系统不会伪造缺失字段。

---

## 11. 使用 CSV 或 Excel 数据

如果 AKShare 没有目标材料数据，或者你有供应商报价、行业指数或内部采购数据，可以使用 CSV 或 Excel。

### 11.1 最低字段要求

至少需要：

```text
instrument_code
trade_date
close
```

示例 CSV：

```csv
instrument_code,trade_date,close,currency,unit,source
MY_INDEX,2025-01-02,100.50,EUR,kg,Supplier index file
MY_INDEX,2025-01-03,101.20,EUR,kg,Supplier index file
MY_INDEX,2025-01-06,99.80,EUR,kg,Supplier index file
```

推荐字段：

```text
source
material_id
material_name
category
instrument_code
instrument_name
contract
trade_date
open
high
low
close
settlement
volume
currency
unit
exchange
fetched_at
is_continuous_contract
data_quality_flag
```

### 11.2 数据要求

- 日期应能被识别为标准日期
- 收盘价必须为正数
- 同一品种、同一交易日不应有多条冲突记录
- 每行应使用一致的币种和单位
- 数据源名称应真实、可追溯
- 模拟数据必须明确标记

### 11.3 Excel 导入

Streamlit 支持上传：

```text
.csv
.xlsx
```

Excel 默认读取第一个工作表。建议第一行使用标准字段名称，不要使用合并单元格。

---

## 12. 命令行趋势分析

下载或准备 CSV 后，运行：

```bash
python -m raw_material_assistant.main analyze \
  --material copper \
  --csv data/raw/VERIFIED_AKSHARE_SYMBOL.csv
```

系统将输出 JSON 格式的趋势结果，包括：

```text
latest
observation_start
observation_end
observations
ma_5
ma_20
ma_60
ma_120
ma_250
change_1m
change_3m
change_6m
change_12m
change_ytd
recent_high
recent_low
distance_from_high
distance_from_low
volatility_20
volatility_60
trend_direction
trend_strength
data_completeness
```

变化率使用交易日期匹配，不会简单假设一个月等于 30 条数据。

趋势分类包括：

```text
strong_decrease
moderate_decrease
stable
moderate_increase
strong_increase
insufficient_data
```

阈值在以下文件中配置：

```text
config/settings.yaml
```

示例：

```yaml
trend_thresholds:
  strong_decrease: -0.10
  moderate_decrease: -0.03
  moderate_increase: 0.03
  strong_increase: 0.10
```

含义示例：

- 低于或等于 -10%：强下降
- -10% 至 -3%：中度下降
- -3% 至 +3%：稳定
- +3% 至 +10%：中度上涨
- 高于或等于 +10%：强上涨

这些阈值只是默认分析规则，可根据企业采购政策修改。

---

## 13. 启动 Streamlit 图形界面

在项目根目录运行：

```bash
streamlit run src/raw_material_assistant/ui/streamlit_app.py
```

正常情况下，浏览器会打开：

```text
http://localhost:8501
```

如果浏览器没有自动打开，请复制终端显示的 Local URL 到浏览器。

指定其他端口：

```bash
streamlit run src/raw_material_assistant/ui/streamlit_app.py \
  --server.port 8502
```

停止程序：

```text
Ctrl + C
```

---

## 14. Streamlit 页面使用说明

### 14.1 Dashboard

用于查看：

- 当前加载的数据
- 数据更新时间
- 材料或品种概览
- 主要涨跌幅
- 数据质量状态

如果没有加载真实数据，页面会提示：

```text
No real data loaded. DEMO_MODE does not auto-create data.
```

这是正常的安全行为。

### 14.2 Material Analysis

操作步骤：

1. 打开 `Material Analysis`。
2. 选择数据源：`CSV / Excel` 或 `AKShare`。
3. 如果使用 AKShare，输入经过验证的代码。
4. 选择开始日期和结束日期。
5. 点击 `Fetch from AKShare`。
6. 检查数据源、代码、币种、单位和连续合约状态。
7. 查看趋势指标和图表。

如果使用 CSV/Excel：

1. 选择 `CSV / Excel`。
2. 上传数据文件。
3. 选择 `Instrument`。
4. 查看趋势 JSON。
5. 查看价格、MA20 和 MA60 图表。
6. 查看 1、3、6、12 个月涨跌幅柱状图。

重要：在使用图表结论前，必须确认币种和单位。若显示 `N/A`，说明数据源没有提供，需要人工补充。

### 14.3 Supplier Cost Model

输入字段：

- Supplier：供应商名称
- Part number：零件号
- Current unit price：当前单价
- Annual quantity：年需求量
- Raw material share：原材料成本占比
- Pass-through factor：传导系数
- Verified material price change：经过验证的材料价格变化率

例如，材料价格下降 10%，输入：

```text
-0.10
```

如果零件价格为 10 EUR，材料占比为 40%，传导系数为 70%，则理论零件价格影响并不是 -10%，而是：

```text
40% × -10% × 70% = -2.8%
```

系统会在理论影响的基础上计算：

- Conservative：保守目标
- Base：基准目标
- Aggressive：进取目标
- 每件预计节省
- 年度预计节省

默认谈判系数位于：

```yaml
negotiation_factors:
  conservative: 0.50
  base: 0.70
  aggressive: 0.90
```

### 14.4 Negotiation Assistant

操作步骤：

1. 选择语言：`de` 或 `en`。
2. 选择语气：
   - `cooperative`
   - `data_driven`
   - `firm`
3. 输入收件人。
4. 输入供应商名称。
5. 输入一个或多个零件号，使用英文逗号分隔。
6. 输入客观的数据证据摘要。
7. 选择证据置信度。
8. 输入目标降价幅度。
9. 点击 `Generate draft`。

目标降价输入使用小数，例如：

```text
0.02
```

表示：

```text
2%
```

页面会分别显示：

```text
Betreff / Subject
Body
```

德语邮件不会自动添加：

```text
Mit freundlichen Grüßen
```

也不会添加签名档。

如果置信度选择 `low`，系统会自动切换到 Open-Book Cost Review，不会直接宣称供应商必须降价。

可以点击 `Export TXT` 下载邮件草稿。

### 14.5 Reports

点击：

```text
Export Excel snapshot
```

然后下载：

```text
raw_material_report.xlsx
```

Excel 包含以下工作表：

- Executive Summary
- Material Prices
- Trend Analysis
- Supplier Parts
- Cost Model
- Negotiation Targets
- Data Sources
- Assumptions
- Data Quality

如果某个工作表没有可用数据，会显示：

```text
No data supplied
```

---

## 15. 供应商和零件配置

配置示例位于：

```text
config/suppliers.yaml.example
```

建议复制为：

```text
config/suppliers.yaml
```

示例：

```yaml
suppliers:
  SUPPLIER_ID:
    supplier_name: Example Supplier
    supplier_number: SUPPLIER_ID
    parts:
      - part_number: PART-001
        part_description: Example part
        annual_quantity: 10000
        current_unit_price: 10.0
        currency: EUR
        material_type: copper
        part_weight_kg: null
        scrap_rate: 0.05
        raw_material_share: 0.40
        conversion_cost_share: 0.35
        logistics_share: 0.10
        other_cost_share: 0.15
        agreed_index: null
        baseline_date: null
        baseline_index_value: null
        pass_through_factor: 0.70
```

请用真实供应商和零件信息替换示例值。

各成本占比之和应进行业务核对。项目不会假设所有字段自动加总为 100%。

---

## 16. 成本模型说明

### 16.1 模式 A：材料成本占比法

公式：

```text
estimated_price_effect =
raw_material_share
× material_price_change
× pass_through_factor
```

适用场景：

- 已知材料在零件价格中的占比
- 已知或约定材料指数
- 没有精确的零件净材料重量

示例：

```text
材料占比：40%
材料价格变化：-10%
传导系数：70%
```

计算：

```text
0.40 × -0.10 × 0.70 = -0.028
```

理论零件价格影响：

```text
-2.8%
```

### 16.2 模式 B：重量法

公式：

```text
estimated_material_saving_per_part =
part_weight_kg
× adjusted_material_price_reduction_per_kg
× (1 + scrap_rate)
× pass_through_factor
```

适用场景：

- 已知零件材料净重
- 已知废料率
- 已知材料每公斤价格变化
- 材料牌号和价格单位能够匹配

注意：如果市场报价是元/吨，需要先换算成元/公斤。

```text
元/公斤 = 元/吨 ÷ 1000
```

不要把不同币种或不同单位直接代入同一公式。

---

## 17. 连续合约和换月风险

单一到期合约不能简单拼接成长期价格序列。

项目提供：

```text
continuous_contract_service.py
```

当前支持：

- 按成交量选择主力合约
- 保存换月日期
- 保存旧合约和新合约
- 计算换月跳空
- 使用加法后复权降低换月跳空干扰
- 标记连续合约构造方法

但如果 AKShare 已提供主力或连续序列，应优先使用该合法数据源提供的序列，并记录接口名称。

正式谈判前应确认：

- 连续合约是前复权、后复权还是不复权
- 主力选择基于成交量还是持仓量
- 换月日是什么时候
- 指数是否代表可交割牌号
- 报告中的涨跌是否受到换月影响

如果无法可靠处理换月，不应输出强结论。

---

## 18. 币种和单位转换

项目支持保存以下审计信息：

```text
original_price
original_currency
fx_rate
fx_rate_date
fx_source
original_unit
unit_factor
```

例如，将 USD 转换为 EUR 时，不仅保存换算后的价格，还保存：

- 原始 USD 价格
- 使用的汇率
- 汇率日期
- 汇率来源

单位转换示例：

```text
1 吨 = 1000 公斤
```

将每吨价格转换为每公斤价格时，价格乘数为：

```text
0.001
```

不得只修改单位文本而不转换数值。

---

## 19. 邮件生成原则

系统生成的邮件遵循以下规则：

- 市场价格变化与零件成本影响分开说明
- 不把估算描述为事实
- 不夸大证据
- 要求供应商检查材料成本基础
- 要求供应商提供明确、可核实的答复
- 证据不足时只要求 Open-Book Review
- 不自动发送邮件
- 德语邮件不包含结束语和签名档

三种主要风格：

### Cooperative

强调长期合作和共同进行成本审查。

### Data-driven

强调数据来源、观察周期、变化幅度和计算逻辑。

### Firm

明确提出目标、回复期限和建议生效日期，但仍保持礼貌和专业。

---

## 20. Excel 报告使用

命令行导出：

```bash
python -m raw_material_assistant.main export-report
```

默认输出：

```text
data/exports/raw_material_report.xlsx
```

报告中的重点核验内容：

- 数据源是否清楚
- 品种或合约是否正确
- 观察期是否正确
- 币种和单位是否一致
- 是否为连续合约
- 材料占比是否有依据
- 传导系数是否符合合同或谈判假设
- 是否记录汇率来源
- 是否记录缺失数据
- 是否清楚标示代理指标

---

## 21. 常用命令汇总

检查配置：

```bash
python -m raw_material_assistant.main check-config
```

发现 AKShare 期货品种：

```bash
python -m raw_material_assistant.main discover-instruments
```

下载价格：

```bash
python -m raw_material_assistant.main fetch-prices --instrument VERIFIED_AKSHARE_SYMBOL
```

分析价格：

```bash
python -m raw_material_assistant.main analyze --material copper --csv data/raw/VERIFIED_AKSHARE_SYMBOL.csv
```

供应商分析入口：

```bash
python -m raw_material_assistant.main supplier-analysis --supplier SUPPLIER_ID
```

生成德语邮件入口：

```bash
python -m raw_material_assistant.main generate-email --supplier SUPPLIER_ID --language de
```

导出 Excel：

```bash
python -m raw_material_assistant.main export-report
```

启动 Streamlit：

```bash
streamlit run src/raw_material_assistant/ui/streamlit_app.py
```

运行测试：

```bash
pytest
```

当前版本中，完整的供应商成本输入和邮件生成建议优先使用 Streamlit 页面。CLI 中的供应商分析和邮件命令会在缺少经过验证的市场分析与供应商配置时停止，以避免输出不可靠结论。

---

## 22. 常见错误和解决方法

### 22.1 `No module named 'akshare'`

原因：AKShare 未安装，或者虚拟环境没有激活。

解决：

```bash
source .venv/bin/activate
pip install -e ".[dev]"
```

Windows：

```powershell
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
```

### 22.2 `AKShare is not installed`

解决：

```bash
pip install --upgrade akshare
```

然后检查版本：

```bash
python -c "import akshare as ak; print(ak.__version__)"
```

### 22.3 AKShare 返回空数据

可能原因：

- 输入代码不适用于当前接口
- 代码大小写不正确
- 该代码是品种根代码，不是历史合约代码
- 上游数据页面暂时不可用
- 网络限制或代理问题
- 选择的日期范围没有交易记录
- AKShare 接口发生变化

处理步骤：

1. 运行 `discover-instruments`。
2. 查看 AKShare 官方期货文档。
3. 缩短日期范围。
4. 确认具体合约或连续合约代码。
5. 升级 AKShare。
6. 使用 CSV/Excel 作为备用数据源。

### 22.4 `response is missing fields`

原因：AKShare 上游接口字段发生变化，或者选择了不兼容的接口。

系统会显示实际收到的字段。请：

1. 记录 AKShare 版本。
2. 对照 AKShare 文档。
3. 更新 `akshare_source.py` 中的字段映射。
4. 重新运行测试。

不要在字段不明确时强行继续分析。

### 22.5 `No records inside start to end`

原因：选择日期范围内没有可用交易数据。

解决：

- 扩大日期范围
- 检查合约上市和到期时间
- 检查是否输入了已到期或尚未上市的合约
- 改用连续合约或正确的具体合约

### 22.6 Streamlit 页面打不开

确认终端中出现：

```text
Local URL: http://localhost:8501
```

如果端口被占用：

```bash
streamlit run src/raw_material_assistant/ui/streamlit_app.py --server.port 8502
```

如果是公司网络环境，还需检查防火墙和代理策略。

### 22.7 PowerShell 阻止激活脚本

可在当前用户范围调整策略：

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

然后重新激活：

```powershell
.\.venv\Scripts\Activate.ps1
```

### 22.8 Excel 文件无法写入

常见原因：目标 Excel 正在被 Excel 程序打开。

解决：

1. 关闭正在打开的报告文件。
2. 确认 `data/exports/` 有写权限。
3. 再次执行导出命令。

---

## 23. 数据质量检查清单

每次分析前，建议确认：

- [ ] 数据源名称明确
- [ ] AKShare 接口名称已记录
- [ ] 原始来源能够追溯
- [ ] 品种代码经过实际测试
- [ ] 合约类型明确
- [ ] 观察开始日期和结束日期明确
- [ ] 收盘价或结算价字段明确
- [ ] 币种明确
- [ ] 单位明确
- [ ] 重复记录已经处理
- [ ] 缺失交易日已检查
- [ ] 合约换月已经检查
- [ ] 极端价格已检查
- [ ] 直接指标和代理指标已区分
- [ ] 数据完整性达到内部要求
- [ ] 模拟数据没有被标记为真实数据

---

## 24. 采购谈判准备清单

在向供应商提出降价要求前，建议准备：

- [ ] 原材料或代理指标名称
- [ ] 数据来源和接口
- [ ] 具体合约或连续合约方法
- [ ] 观察期
- [ ] 1、3、6、12 个月变化率
- [ ] 当前价格相对高点和低点的位置
- [ ] 移动平均线位置
- [ ] 零件材料重量
- [ ] 材料牌号
- [ ] 废料率
- [ ] 原材料成本占比
- [ ] 当前零件价格
- [ ] 年需求量
- [ ] 基准日期和基准指数
- [ ] 合同中的调价条款
- [ ] 传导系数
- [ ] 汇率规则
- [ ] 供应商库存周期
- [ ] 能源、人工和物流变化
- [ ] 供应商可能提出的反驳
- [ ] 要求供应商回复的日期
- [ ] 建议价格生效日期

---

## 25. 安全要求

- 不要把 `.env` 提交到 Git。
- 不要把密码或邮件凭据写入代码。
- 不要在日志中输出 Token、密码或 Secret。
- 不要把供应商敏感成本数据提交到公开仓库。
- 不要使用未经授权的市场数据。
- 不要由程序自动发送供应商邮件。
- 导出报告后应根据公司的信息分类规则保存。
- 如使用 PostgreSQL，应通过环境变量配置连接信息。

---

## 26. Git 使用建议

初始化仓库：

```bash
git init
git add .
git commit -m "Initial AKShare raw material assistant"
```

提交前检查：

```bash
git status
```

确认以下内容没有被提交：

```text
.env
*.db
data/raw/*
data/processed/*
data/exports/*
```

`.gitignore` 已包含这些默认规则。

---

## 27. 联网验证建议

由于 AKShare 依赖公开上游接口，在正式使用前应进行一次联网验证：

1. 记录 Python 版本。
2. 记录 AKShare 版本。
3. 运行 `check-config`。
4. 运行 `discover-instruments`。
5. 测试一个经过确认的具体合约。
6. 测试一个经过确认的连续或主力合约。
7. 对照原始页面人工抽查至少 3 个交易日。
8. 核对开盘、最高、最低、收盘和成交量。
9. 核对币种和单位。
10. 检查日期连续性和重复记录。
11. 检查换月日期。
12. 保存接口名称、获取时间和验证记录。

建议把实际验证结果作为企业内部的数据源审批记录保存。

---

## 28. 当前版本的已知限制

- AKShare 上游接口可能变化。
- 当前项目不会自动推断所有 AKShare 历史合约代码。
- 当前不会自动获取企业专用汇率。
- 当前不会自动判断供应商使用的具体材料牌号。
- 当前不会自动读取采购合同中的调价公式。
- 当前不会自动发送邮件。
- CLI 的供应商分析和邮件功能仍需要与完整的供应商数据工作流进一步集成。
- Excel 工作表结构已经建立，但合同专属公式需要根据企业规则扩展。
- 数据库仓储层已建立基础结构，尚未覆盖所有分析快照和供应商数据的持久化流程。

---

## 29. 推荐的实际使用流程

建议采购人员按以下顺序操作：

### 第一步：安装与检查

```bash
pip install -e ".[dev]"
python -m raw_material_assistant.main check-config
pytest
```

### 第二步：发现品种

```bash
python -m raw_material_assistant.main discover-instruments
```

### 第三步：确认指标

确认：

- 材料名称
- AKShare 代码
- 交易所
- 合约类型
- 币种
- 单位
- 直接指标或代理指标

### 第四步：获取真实数据

```bash
python -m raw_material_assistant.main fetch-prices --instrument VERIFIED_AKSHARE_SYMBOL
```

或者上传经过验证的 CSV/Excel。

### 第五步：分析趋势

```bash
python -m raw_material_assistant.main analyze --material copper --csv data/raw/VERIFIED_AKSHARE_SYMBOL.csv
```

### 第六步：核对零件成本条件

收集：

- 零件重量
- 材料成本比例
- 废料率
- 当前价格
- 年需求量
- 传导系数
- 基准价格

### 第七步：计算谈判目标

在 Streamlit 的 `Supplier Cost Model` 中输入参数，获得三档目标。

### 第八步：生成邮件

在 `Negotiation Assistant` 中生成德语或英语邮件，并由采购人员检查：

- 数字是否正确
- 观察期是否正确
- 数据来源是否正确
- 降价幅度是否符合谈判策略
- 生效日期是否符合合同
- 语气是否适合供应商关系

### 第九步：导出报告

```bash
python -m raw_material_assistant.main export-report
```

### 第十步：人工审批和发送

报告和邮件必须经过采购人员审核。程序不会自动发送。

---

## 30. 技术支持信息

排查问题时，请准备以下信息，但不要包含密码或供应商机密：

```text
操作系统：
Python 版本：
AKShare 版本：
项目版本：
执行命令：
错误消息：
使用的 AKShare 接口：
使用的品种或合约代码：
日期范围：
返回字段名称：
```

查看版本：

```bash
python --version
python -c "import akshare as ak; print(ak.__version__)"
python -c "import pandas as pd; print(pd.__version__)"
streamlit version
```

不要在问题截图或日志中包含：

- 密码
- 数据库凭据
- 邮件凭据
- 未公开的供应商报价
- 未经授权的成本明细

---

## 31. 最终说明

这个项目的正确使用方式不是“看到原材料下跌 10%，就要求零件价格下降 10%”。正确流程是：

1. 验证市场数据。
2. 确认材料和指标匹配程度。
3. 区分单合约、主力合约和连续合约。
4. 统一币种和单位。
5. 计算市场价格变化。
6. 结合材料成本占比、重量、废料率和传导系数。
7. 单独评估能源、人工、物流、汇率和库存。
8. 形成保守、基准和进取谈判目标。
9. 生成客观、专业、可追溯的邮件草稿。
10. 由采购人员完成最终判断和发送。

所有分析结果均应被视为采购谈判支持信息，而不是自动成立的供应商降价义务。
