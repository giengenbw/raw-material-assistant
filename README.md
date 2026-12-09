<p align="center">
  <img src="assets/logo.png" alt="Raw Material Price Intelligence" width="128" />
</p>

<h1 align="center">Raw Material Price Intelligence</h1>

<p align="center">Internal assistant for metal and plastics market indicators, part-price scenarios, and supplier negotiation drafts. This checkout is not a runnable package.</p>

<p align="center">
  <a href="#readme-en"><img alt="English" src="https://img.shields.io/badge/English-EN-0F766E?style=for-the-badge" /></a>
  <a href="#readme-de"><img alt="Deutsch" src="https://img.shields.io/badge/Deutsch-DE-0F766E?style=for-the-badge" /></a>
  <a href="#readme-zh"><img alt="中文" src="https://img.shields.io/badge/%E4%B8%AD%E6%96%87-ZH-0F766E?style=for-the-badge" /></a>
</p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/Python-3-3776AB?style=flat-square&logo=python&logoColor=white" />
  <img alt="version" src="https://img.shields.io/badge/version-0.1.0-0F172A?style=flat-square" />
  <img alt="status" src="https://img.shields.io/badge/status-source-B45309?style=flat-square" />
</p>

<a id="readme-en"></a>

## English

### Overview

The source describes a local purchasing tool. It fetches or imports price series, computes trading-date trends, estimates a part-price effect from a material share or a weight, and renders German or English email drafts. It does not send mail, place orders, or treat a futures price as the supplier's purchase cost.

`logging_config.py` sets `__version__ = "0.1.0"`. There is no `LICENSE` file. There is no usable dependency manifest: `requirements.txt` and `pyproject.toml` currently hold email text, not package metadata.

The files in this directory are a flat, misnamed dump. Modules import `raw_material_assistant`, `config/materials.yaml`, `config/settings.yaml`, and `templates/email_{language}_{tone}.txt.j2`. That layout is not what is on disk. Do not follow an older README that assumes `src/raw_material_assistant`, `streamlit run`, or `python -m raw_material_assistant.main`.

### What it does

The behaviours below are what the source text implements. The path is the file that currently contains that text, not the import name the code expects.

Price access:

- `excel_report.py` defines `BasePriceDataSource` (`test_connection`, `list_available_instruments`, `fetch_daily_prices`, `get_source_metadata`).
- `charts.py` is `AKSharePriceDataSource`. It calls AKShare `futures_rule`, then tries `futures_main_sina` and, if needed, `futures_zh_daily_sina`. Empty or failed calls raise `DataSourceError`. History from `futures_main_sina` is marked `is_continuous_contract`. The adapter does not invent instruments or missing fields.
- `summary_report.py` is `CSVPriceDataSource` for `.csv`, `.xlsx`, and `.xlsm`. Required columns are `instrument_code`, `trade_date`, and `close`.
- `__init__ (5).py` is a sequential fallback. If every source fails, it raises; it does not fabricate prices.
- `test_akshare_source.py` is `PriceService`, which normalises the fetched frame.

Cleaning and trend (`streamlit_app.py` is the normaliser, not a UI; `test_contract_roll.py` is `analyze_trend`):

- Dates are parsed, duplicate `(instrument_code, trade_date)` rows keep the last row, and `close` must be present and positive.
- `convert_currency` and `convert_unit` keep the original price, currency or unit, rate or factor, rate date, and rate source.
- Moving averages: 5, 20, 60, 120, 250 observations when enough rows exist.
- Changes for 1, 3, 6, and 12 months, plus year-to-date, use the last close on or before the target date. They do not assume one month equals 30 rows.
- Also computed: recent high and low over `lookback_days` (default 365), distance from those points, and 20- and 60-observation volatility scaled by `sqrt(252)`.
- Direction uses the 3-month change, or the 1-month change if the 3-month value is missing. With the thresholds stored in `suppliers.yaml.example`: `strong_decrease` at or below -0.10, `moderate_decrease` at or below -0.03, `stable` below 0.03, `moderate_increase` below 0.10, otherwise `strong_increase`. Fewer than two closes raises `InsufficientDataError`.

Cost and negotiation (`email_en_data_driven.txt.j2` and `email_en_open_book.txt.j2` hold this code):

```text
share mode:  theoretical effect = raw_material_share * material_price_change * pass_through_factor
weight mode: saving per part = part_weight_kg * max(0, -material_change_per_kg) * (1 + scrap_rate) * pass_through_factor
```

Negotiation factors in `suppliers.yaml.example` are `conservative` 0.50, `base` 0.70, `aggressive` 0.90, applied to the positive magnitude of the theoretical effect. The cost function labels the result as a negotiation reference, not an audit or a contract price. `build_advice` sets confidence to `low` when `data_completeness` is below 0.85 or the direction is `insufficient_data`.

Mail (`email_en_firm.txt.j2` is `EmailService`): drafts only. Language must be `de` or `en`. Confidence `low` selects the `open_book` template instead of the requested tone. The renderer loads `templates/` next to the package parent and splits on a `---` line into subject and body. `review_required` is true. No send function exists.

Charts and export: `email_service.py` builds a Plotly close chart with MA 20 and MA 60, and a bar of 1/3/6/12-month changes. `negotiation_service.py` writes an Excel file with sheets `Executive Summary`, `Material Prices`, `Trend Analysis`, `Supplier Parts`, `Cost Model`, `Negotiation Targets`, `Data Sources`, `Assumptions`, and `Data Quality`. A missing sheet becomes `No data supplied`.

Persistence fragments: `email_de_cooperative.txt.j2` creates a SQLAlchemy session; `email_de_data_driven.txt.j2` maps `price_records`. `main.py` is a settings loader, not the CLI. Defaults: `sqlite:///data/raw_material_assistant.db`, currency `EUR`, language `de`, `demo_mode` false, log level `INFO`, cache TTL 12 hours. `database.py` redacts log text that looks like `token`, `password`, or `secret`.

`settings.yaml` is the material catalogue, not the threshold file. Keys, all with `instrument_code: null` and `is_direct_indicator: false`: `copper`, `aluminium`, `steel`, `stainless_steel`, `nickel`, `zinc`, `polypropylene`, `polyethylene`, `pvc`, `abs`. No contract code is pre-filled. `download` (no extension) is an example supplier record `SUPPLIER_ID` / `PART-001`.

The CLI text in `price_repository.py` defines `check-config`, `discover-instruments`, `fetch-prices --instrument --days` (default 400, writes `data/raw/<instrument>.csv`), `analyze --material --csv` (requires `--csv`), `supplier-analysis`, `generate-email --language de|en`, and `export-report`. `supplier-analysis` and `generate-email` raise an error telling the operator to use a Streamlit workflow. No Streamlit application is in this checkout.

### Repository layout

Names do not match contents. Empty files: `__init__ (3).py`, `__init__ (4).py`, `base.py`, `cost_model_service.py`, `download (2)`, `email_de_open_book.txt.j2`, `trend_service.py`. `__init__.py` is a binary ZIP/Office package, not Python; do not treat it as source and do not commit any personal data extracted from it.

Jinja-style draft text, again under the wrong names:

| File on disk | Draft |
|---|---|
| `pyproject.toml` | English, data-based price review |
| `requirements.txt` | English, open-book cost review |
| `env.example` | German, Open-Book-Kostenprüfung |
| `download (7)` | English, joint cost-base review |
| `test_data_sources.py` | German, gemeinsame Überprüfung der Kostenbasis |
| `test_email_service.py` | German, datenbasierte Preisüberprüfung |
| `test_trend_service.py` | German, erforderliche Preisüberprüfung |

An English firm-tone template and a file that is both named and filled as `email_de_open_book.txt.j2` are not present. Files named `test_*.py` are not a pytest suite in this tree.

### Requirements

Not installable from the files as stored. A restored package would import, among others, `pandas`, `numpy`, `pydantic`, `pydantic-settings`, `PyYAML`, `SQLAlchemy`, `openpyxl`, `plotly`, `Jinja2`, `akshare`, and `tenacity`. Versions are not recorded here. AKShare needs network access to its public upstream pages and a symbol that has been checked against `futures_rule`; root codes such as `CU` are not assumed to be valid history symbols.

### Quick start

There is no quick start that runs against this directory. `python -m raw_material_assistant.main` will fail because the package, `config/`, and `templates/` directories are absent, and the CLI body is stored as `price_repository.py`.

Before any use:

1. Put each module back under the import path it uses (`raw_material_assistant.models`, `.config`, `.data_sources`, `.services`, `.reports`, `templates/`).
2. Point material data at `config/materials.yaml` and thresholds at `config/settings.yaml`. On disk those texts are `settings.yaml` and `suppliers.yaml.example`.
3. Confirm a contract or continuous symbol with `discover-instruments` before `fetch-prices`. The catalogue does not guess one.
4. Keep `DEMO_MODE` false unless demo rows are explicitly marked. The settings default is false, and the source does not synthesise a price history when a download fails.

### Notes

- A market move is an indicator. Supplier cost also depends on grade, purchase timing, inventory, hedges, FX, conversion, energy, labour, logistics, and margin. The cost functions state this.
- Currency and unit must be converted before they enter one formula. The weight formula expects a per-kilogram price change. A per-tonne quote has to be scaled first; the code does not do that conversion by itself.
- Continuous series: `email_en_cooperative.txt.j2` builds a volume-selected, additive back-adjusted series and records roll date, old contract, new contract, and gap. Prefer a continuous series the source already publishes, and record which endpoint produced it. Do not state a strong conclusion if the roll cannot be explained.
- Email output is a draft for a buyer to edit and send manually.
- Do not commit `.env`, downloaded prices, supplier workbooks, or the binary `__init__.py` if it contains business data.
- `cache_ttl_hours` is loaded and not referenced by the other fragments in this checkout.

<a id="readme-de"></a>

## Deutsch

### Überblick

Der Quelltext beschreibt ein lokales Einkaufswerkzeug. Es bezieht oder importiert Preisreihen, rechnet Trends auf Handelstagen, schätzt eine Teilepreiswirkung aus einem Materialanteil oder einem Gewicht und erzeugt Entwürfe auf Deutsch oder Englisch. Es versendet keine E-Mail, legt keine Bestellung an und setzt einen Terminpreis nicht mit den Beschaffungskosten des Lieferanten gleich.

`logging_config.py` setzt `__version__ = "0.1.0"`. Eine `LICENSE`-Datei fehlt. Es gibt keine verwendbare Abhängigkeitsliste: `requirements.txt` und `pyproject.toml` enthalten derzeit E-Mail-Text, keine Paketmetadaten.

Die Dateien in diesem Ordner sind eine flache, falsch benannte Ablage. Die Module importieren `raw_material_assistant`, `config/materials.yaml`, `config/settings.yaml` und `templates/email_{language}_{tone}.txt.j2`. Diese Struktur liegt nicht auf der Platte. Eine ältere README, die `src/raw_material_assistant`, `streamlit run` oder `python -m raw_material_assistant.main` voraussetzt, gilt für diesen Stand nicht.

### Funktion

Die folgenden Verhaltensweisen stehen im Quelltext. Der Pfad ist die Datei, die den Text derzeit enthält, nicht der Importname, den der Code erwartet.

Preise:

- `excel_report.py` definiert `BasePriceDataSource` (`test_connection`, `list_available_instruments`, `fetch_daily_prices`, `get_source_metadata`).
- `charts.py` ist `AKSharePriceDataSource`. Aufgerufen werden AKShare `futures_rule`, danach `futures_main_sina` und bei Bedarf `futures_zh_daily_sina`. Leere oder fehlgeschlagene Aufrufe ergeben `DataSourceError`. Historie aus `futures_main_sina` wird als `is_continuous_contract` markiert. Der Adapter erfindet weder Instrumente noch fehlende Felder.
- `summary_report.py` ist `CSVPriceDataSource` für `.csv`, `.xlsx` und `.xlsm`. Pflichtspalten: `instrument_code`, `trade_date`, `close`.
- `__init__ (5).py` ist ein sequenzieller Fallback. Schlagen alle Quellen fehl, wird eine Ausnahme ausgelöst; Preise werden nicht erfunden.
- `test_akshare_source.py` ist `PriceService` und normalisiert den geladenen Rahmen.

Bereinigung und Trend (`streamlit_app.py` ist der Normalisierer, keine Oberfläche; `test_contract_roll.py` ist `analyze_trend`):

- Daten werden gelesen, doppelte Paare `(instrument_code, trade_date)` behalten die letzte Zeile, `close` muss vorhanden und positiv sein.
- `convert_currency` und `convert_unit` behalten Originalpreis, Währung oder Einheit, Kurs oder Faktor, Kursdatum und Kursquelle.
- Gleitende Mittel: 5, 20, 60, 120 und 250 Beobachtungen, sofern genug Zeilen vorliegen.
- Änderungen über 1, 3, 6 und 12 Monate sowie seit Jahresbeginn verwenden den letzten Schlusskurs am oder vor dem Zieldatum. Ein Monat wird nicht als 30 Zeilen angenommen.
- Zusätzlich: Hoch und Tief über `lookback_days` (Standard 365), Abstand dazu, sowie Volatilität über 20 und 60 Beobachtungen, skaliert mit `sqrt(252)`.
- Die Richtung nutzt die Drei-Monats-Änderung, ersatzweise die Ein-Monats-Änderung. Schwellen in `suppliers.yaml.example`: `strong_decrease` bei oder unter -0.10, `moderate_decrease` bei oder unter -0.03, `stable` unter 0.03, `moderate_increase` unter 0.10, sonst `strong_increase`. Weniger als zwei Schlüsse ergeben `InsufficientDataError`.

Kosten und Verhandlung (der Code steht in `email_en_data_driven.txt.j2` und `email_en_open_book.txt.j2`):

```text
Anteilsmodus:  theoretische Wirkung = raw_material_share * material_price_change * pass_through_factor
Gewichtsmodus: Ersparnis je Teil = part_weight_kg * max(0, -material_change_per_kg) * (1 + scrap_rate) * pass_through_factor
```

Die Faktoren in `suppliers.yaml.example` sind `conservative` 0.50, `base` 0.70 und `aggressive` 0.90, angewandt auf den positiven Betrag der theoretischen Wirkung. Die Kostenfunktion bezeichnet das Ergebnis als Verhandlungsbezug, nicht als Prüfung und nicht als Vertragspreis. `build_advice` setzt die Sicherheit auf `low`, wenn `data_completeness` unter 0.85 liegt oder die Richtung `insufficient_data` ist.

E-Mail (`email_en_firm.txt.j2` ist `EmailService`): nur Entwürfe. Die Sprache muss `de` oder `en` sein. Sicherheit `low` wählt die Vorlage `open_book` statt des gewünschten Tons. Der Renderer lädt `templates/` neben dem Paketelternordner und trennt an einer Zeile `---` in Betreff und Text. `review_required` ist wahr. Eine Sendefunktion gibt es nicht.

Grafik und Export: `email_service.py` zeichnet mit Plotly den Schlusskurs samt MA 20 und MA 60 sowie einen Balken der Änderungen über 1/3/6/12 Monate. `negotiation_service.py` schreibt eine Excel-Datei mit den Blättern `Executive Summary`, `Material Prices`, `Trend Analysis`, `Supplier Parts`, `Cost Model`, `Negotiation Targets`, `Data Sources`, `Assumptions` und `Data Quality`. Ein fehlendes Blatt wird zu `No data supplied`.

Persistenzfragmente: `email_de_cooperative.txt.j2` erzeugt eine SQLAlchemy-Sitzung; `email_de_data_driven.txt.j2` bildet `price_records` ab. `main.py` lädt Einstellungen und ist nicht die Kommandozeile. Standards: `sqlite:///data/raw_material_assistant.db`, Währung `EUR`, Sprache `de`, `demo_mode` falsch, Protokollstufe `INFO`, Cache-TTL 12 Stunden. `database.py` schwärzt Protokolltext, der wie `token`, `password` oder `secret` aussieht.

`settings.yaml` ist der Materialkatalog, nicht die Schwellendatei. Schlüssel, alle mit `instrument_code: null` und `is_direct_indicator: false`: `copper`, `aluminium`, `steel`, `stainless_steel`, `nickel`, `zinc`, `polypropylene`, `polyethylene`, `pvc`, `abs`. Ein Kontraktcode ist nicht vorausgefüllt. `download` (ohne Endung) ist ein Beispieleintrag `SUPPLIER_ID` / `PART-001`.

Der Kommandozeilentext in `price_repository.py` definiert `check-config`, `discover-instruments`, `fetch-prices --instrument --days` (Standard 400, schreibt `data/raw/<instrument>.csv`), `analyze --material --csv` (`--csv` ist erforderlich), `supplier-analysis`, `generate-email --language de|en` und `export-report`. `supplier-analysis` und `generate-email` brechen mit dem Hinweis auf einen Streamlit-Ablauf ab. Eine Streamlit-Anwendung liegt in diesem Checkout nicht vor.

### Verzeichnisstruktur

Namen und Inhalte stimmen nicht überein. Leer sind: `__init__ (3).py`, `__init__ (4).py`, `base.py`, `cost_model_service.py`, `download (2)`, `email_de_open_book.txt.j2`, `trend_service.py`. `__init__.py` ist ein binäres ZIP-/Office-Paket, kein Python; nicht als Quelltext behandeln und keine daraus entnommenen personenbezogenen Daten einchecken.

Jinja-Entwürfe, ebenfalls unter falschen Namen:

| Datei auf der Platte | Entwurf |
|---|---|
| `pyproject.toml` | Englisch, datenbasierte Preisprüfung |
| `requirements.txt` | Englisch, Open-Book-Kostenprüfung |
| `env.example` | Deutsch, Open-Book-Kostenprüfung |
| `download (7)` | Englisch, gemeinsame Kostenbasis |
| `test_data_sources.py` | Deutsch, gemeinsame Überprüfung der Kostenbasis |
| `test_email_service.py` | Deutsch, datenbasierte Preisüberprüfung |
| `test_trend_service.py` | Deutsch, erforderliche Preisüberprüfung |

Eine englische Vorlage im festen Ton und eine Datei, die zugleich `email_de_open_book.txt.j2` heißt und gefüllt ist, fehlen. Dateien namens `test_*.py` sind in diesem Baum keine pytest-Suite.

### Voraussetzungen

Aus den vorhandenen Dateien nicht installierbar. Ein wiederhergestelltes Paket würde unter anderem `pandas`, `numpy`, `pydantic`, `pydantic-settings`, `PyYAML`, `SQLAlchemy`, `openpyxl`, `plotly`, `Jinja2`, `akshare` und `tenacity` importieren. Versionen sind hier nicht festgehalten. AKShare braucht Netz zu den öffentlichen Upstream-Seiten und ein gegen `futures_rule` geprüftes Symbol; Stammcodes wie `CU` gelten nicht als gültige Historienkürzel.

### Schnellstart

Es gibt keinen Schnellstart, der in diesem Verzeichnis läuft. `python -m raw_material_assistant.main` scheitert, weil Paket, `config/` und `templates/` fehlen und der Kommandozeilenrumpf in `price_repository.py` liegt.

Vor jeder Verwendung:

1. Jedes Modul unter den Importpfad zurücklegen, den es verwendet (`raw_material_assistant.models`, `.config`, `.data_sources`, `.services`, `.reports`, `templates/`).
2. Materialdaten auf `config/materials.yaml` und Schwellen auf `config/settings.yaml` zeigen lassen. Auf der Platte stehen diese Texte in `settings.yaml` und `suppliers.yaml.example`.
3. Einen Kontrakt oder eine fortlaufende Reihe mit `discover-instruments` prüfen, bevor `fetch-prices` läuft. Der Katalog rät keinen Code.
4. `DEMO_MODE` falsch lassen, solange Demozeilen nicht ausdrücklich gekennzeichnet sind. Der Standard ist falsch, und der Quelltext erzeugt keine Preishistorie, wenn ein Abruf fehlschlägt.

### Hinweise

- Eine Marktbewegung ist ein Indikator. Die Kosten des Lieferanten hängen zusätzlich von Sorte, Einkaufszeitpunkt, Bestand, Sicherung, Wechselkurs, Verarbeitung, Energie, Personal, Logistik und Marge ab. Die Kostenfunktionen sagen das.
- Währung und Einheit müssen umgerechnet sein, bevor sie in eine Formel eingehen. Die Gewichtsformel erwartet eine Preisänderung je Kilogramm. Eine Notierung je Tonne ist zuvor zu skalieren; der Code tut das nicht von selbst.
- Fortlaufende Reihen: `email_en_cooperative.txt.j2` baut eine nach Volumen gewählte, additiv rückbereinigte Reihe und speichert Rolldatum, alten Kontrakt, neuen Kontrakt und Sprung. Eine bereits von der Quelle veröffentlichte fortlaufende Reihe vorziehen und den Endpunkt benennen. Keine starke Aussage treffen, wenn der Rollenwechsel nicht erklärt werden kann.
- Die E-Mail-Ausgabe ist ein Entwurf, den der Einkauf bearbeitet und von Hand sendet.
- `.env`, heruntergeladene Preise, Lieferantenmappen und die binäre `__init__.py` nicht einchecken, wenn sie Geschäftsdaten enthalten.
- `cache_ttl_hours` wird geladen und von den übrigen Fragmenten in diesem Checkout nicht verwendet.

<a id="readme-zh"></a>

## 中文

### 概述

源代码描述的是一个本地采购工具。它获取或导入价格序列，按交易日计算趋势，用材料占比或重量估算零件价格影响，并生成德语或英语邮件草稿。它不发送邮件，不下达订单，也不把期货价格当作供应商的实际采购成本。

`logging_config.py` 中有 `__version__ = "0.1.0"`。没有 `LICENSE` 文件。也没有可用的依赖清单：`requirements.txt` 和 `pyproject.toml` 当前存放的是邮件正文，不是包元数据。

本目录中的文件是扁平且文件名错位的转储。模块导入 `raw_material_assistant`、`config/materials.yaml`、`config/settings.yaml` 以及 `templates/email_{language}_{tone}.txt.j2`。磁盘上并不是这个结构。不要按照假设存在 `src/raw_material_assistant`、`streamlit run` 或 `python -m raw_material_assistant.main` 的旧说明操作。

### 功能

下面是源代码实际实现的行为。路径是当前存放该文本的文件，不是代码期望的导入名。

价格来源：

- `excel_report.py` 定义 `BasePriceDataSource`（`test_connection`、`list_available_instruments`、`fetch_daily_prices`、`get_source_metadata`）。
- `charts.py` 是 `AKSharePriceDataSource`。它调用 AKShare 的 `futures_rule`，然后尝试 `futures_main_sina`，必要时再尝试 `futures_zh_daily_sina`。空结果或失败会抛出 `DataSourceError`。来自 `futures_main_sina` 的历史被标记为 `is_continuous_contract`。适配器不编造品种，也不填补缺失字段。
- `summary_report.py` 是 `CSVPriceDataSource`，支持 `.csv`、`.xlsx` 和 `.xlsm`。必填列为 `instrument_code`、`trade_date` 和 `close`。
- `__init__ (5).py` 是顺序回退。全部来源失败时抛出错误，不伪造价格。
- `test_akshare_source.py` 是 `PriceService`，对取回的数据做规范化。

清洗与趋势（`streamlit_app.py` 是规范化逻辑，不是界面；`test_contract_roll.py` 是 `analyze_trend`）：

- 解析日期，同一 `(instrument_code, trade_date)` 保留最后一行，`close` 必须存在且为正。
- `convert_currency` 和 `convert_unit` 保留原始价格、币种或单位、汇率或换算系数、汇率日期和汇率来源。
- 移动平均：在样本足够时计算 5、20、60、120、250 个观测。
- 1、3、6、12 个月以及年初至今的变化，使用目标日期当日或之前的最后收盘价，不把一个月当成 30 行。
- 另计算 `lookback_days`（默认 365）内的近期高点、低点、相对距离，以及按 `sqrt(252)` 缩放的 20 与 60 个观测波动率。
- 方向优先用 3 个月变化，若缺失则用 1 个月变化。阈值在 `suppliers.yaml.example`：小于或等于 -0.10 为 `strong_decrease`，小于或等于 -0.03 为 `moderate_decrease`，低于 0.03 为 `stable`，低于 0.10 为 `moderate_increase`，否则为 `strong_increase`。有效收盘不足两条时抛出 `InsufficientDataError`。

成本与谈判（代码位于 `email_en_data_driven.txt.j2` 和 `email_en_open_book.txt.j2`）：

```text
占比法：理论影响 = raw_material_share * material_price_change * pass_through_factor
重量法：单件节省 = part_weight_kg * max(0, -material_change_per_kg) * (1 + scrap_rate) * pass_through_factor
```

`suppliers.yaml.example` 中的谈判系数为 `conservative` 0.50、`base` 0.70、`aggressive` 0.90，作用于理论影响的正值幅度。成本函数把结果标明为谈判参考，不是审计结论，也不是合同价格。当 `data_completeness` 低于 0.85 或方向为 `insufficient_data` 时，`build_advice` 把置信度设为 `low`。

邮件（`email_en_firm.txt.j2` 是 `EmailService`）：只生成草稿。语言必须是 `de` 或 `en`。置信度为 `low` 时改用 `open_book` 模板，而不是所请求的语气。渲染器从包上级目录旁的 `templates/` 加载模板，并按一行 `---` 拆成主题和正文。`review_required` 为真。没有发送函数。

图表与导出：`email_service.py` 用 Plotly 画收盘价以及 MA 20、MA 60，并画 1/3/6/12 个月变化的柱状图。`negotiation_service.py` 写出 Excel，工作表为 `Executive Summary`、`Material Prices`、`Trend Analysis`、`Supplier Parts`、`Cost Model`、`Negotiation Targets`、`Data Sources`、`Assumptions` 和 `Data Quality`。没有数据的工作表写 `No data supplied`。

持久化片段：`email_de_cooperative.txt.j2` 创建 SQLAlchemy 会话；`email_de_data_driven.txt.j2` 映射 `price_records`。`main.py` 是配置加载，不是命令行。默认值为 `sqlite:///data/raw_material_assistant.db`、币种 `EUR`、语言 `de`、`demo_mode` 为 false、日志级别 `INFO`、缓存 TTL 12 小时。`database.py` 会遮盖日志中形如 `token`、`password` 或 `secret` 的文本。

`settings.yaml` 是材料目录，不是阈值文件。材料键的 `instrument_code` 均为 null，`is_direct_indicator` 均为 false：`copper`、`aluminium`、`steel`、`stainless_steel`、`nickel`、`zinc`、`polypropylene`、`polyethylene`、`pvc`、`abs`。没有预填合约代码。无扩展名的 `download` 是示例供应商记录 `SUPPLIER_ID` / `PART-001`。

`price_repository.py` 中的命令行定义了 `check-config`、`discover-instruments`、`fetch-prices --instrument --days`（默认 400 天，写入 `data/raw/<instrument>.csv`）、`analyze --material --csv`（必须提供 `--csv`）、`supplier-analysis`、`generate-email --language de|en` 和 `export-report`。`supplier-analysis` 与 `generate-email` 会报错，并提示改用 Streamlit 流程。本检出中没有 Streamlit 应用。

### 仓库结构

文件名与内容不一致。空文件：`__init__ (3).py`、`__init__ (4).py`、`base.py`、`cost_model_service.py`、`download (2)`、`email_de_open_book.txt.j2`、`trend_service.py`。`__init__.py` 是二进制 ZIP/Office 包，不是 Python；不要把它当作源码，也不要提交从中提取的个人数据。

Jinja 风格草稿同样放在错误的文件名下：

| 磁盘上的文件 | 草稿 |
|---|---|
| `pyproject.toml` | 英语，基于数据的价格复核 |
| `requirements.txt` | 英语，开卷成本复核 |
| `env.example` | 德语，Open-Book-Kostenprüfung |
| `download (7)` | 英语，共同成本基础复核 |
| `test_data_sources.py` | 德语，共同成本基础复核 |
| `test_email_service.py` | 德语，基于数据的价格复核 |
| `test_trend_service.py` | 德语，要求进行的价格复核 |

没有一份内容完整、且文件名正确的英语坚定语气模板，也没有一份既名为又写有正文的 `email_de_open_book.txt.j2`。本目录中名为 `test_*.py` 的文件不是 pytest 测试套件。

### 环境要求

按当前文件无法安装。恢复后的包会导入的库包括 `pandas`、`numpy`、`pydantic`、`pydantic-settings`、`PyYAML`、`SQLAlchemy`、`openpyxl`、`plotly`、`Jinja2`、`akshare` 和 `tenacity`。此处没有记录版本。AKShare 需要能访问其公开上游页面，并且品种代码须对照 `futures_rule` 核实；不应把 `CU` 这类根代码直接当成历史行情代码。

### 快速开始

对本目录没有可执行的快速开始。`python -m raw_material_assistant.main` 会失败，因为包目录、`config/` 和 `templates/` 都不存在，命令行正文放在 `price_repository.py` 中。

使用前：

1. 把每个模块放回它实际导入的路径（`raw_material_assistant.models`、`.config`、`.data_sources`、`.services`、`.reports`、`templates/`）。
2. 让材料数据指向 `config/materials.yaml`，阈值指向 `config/settings.yaml`。在磁盘上，这两份文本分别是 `settings.yaml` 和 `suppliers.yaml.example`。
3. 在 `fetch-prices` 之前用 `discover-instruments` 确认合约或连续合约代码。材料目录不会猜测代码。
4. 除非演示数据被明确标记，否则保持 `DEMO_MODE` 为 false。默认值就是 false；下载失败时，源代码不会编造价格历史。

### 说明

- 市场变动只是指标。供应商成本还取决于牌号、采购时点、库存、套保、汇率、加工、能源、人工、物流和利润。成本函数已经写明这一点。
- 币种和单位必须先换算，再代入同一个公式。重量法期望的是每千克价格变化。每吨报价需要先换算；代码不会自动完成这一步。
- 连续合约：`email_en_cooperative.txt.j2` 按成交量选择主力，并用加法后复权构造序列，同时记录换月日期、旧合约、新合约和跳空。若数据源已经提供连续序列，应优先使用并记录接口名称。无法解释换月时，不应给出强结论。
- 邮件输出是草稿，由采购人员修改后手工发送。
- 不要提交 `.env`、下载的行情、供应商工作簿；若二进制 `__init__.py` 含有业务数据，也不要提交。
- `cache_ttl_hours` 会被加载，但本检出中的其他片段没有使用它。
