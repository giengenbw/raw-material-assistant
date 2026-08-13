"""Auditable multi-sheet Excel export."""
from pathlib import Path
import pandas as pd
from openpyxl.styles import Font, PatternFill
SHEETS=['Executive Summary','Material Prices','Trend Analysis','Supplier Parts','Cost Model','Negotiation Targets','Data Sources','Assumptions','Data Quality']
def export_excel(path: str|Path, datasets: dict[str,pd.DataFrame]) -> Path:
    target=Path(path); target.parent.mkdir(parents=True,exist_ok=True)
    with pd.ExcelWriter(target,engine='openpyxl') as writer:
        for sheet in SHEETS:
            datasets.get(sheet,pd.DataFrame({'Status':['No data supplied']})).to_excel(writer,sheet_name=sheet,index=False)
        for ws in writer.book.worksheets:
            ws.freeze_panes='A2'; ws.auto_filter.ref=ws.dimensions
            for cell in ws[1]: cell.font=Font(bold=True,color='FFFFFF'); cell.fill=PatternFill('solid',fgColor='1F4E78')
            for col in ws.columns: ws.column_dimensions[col[0].column_letter].width=min(45,max(12,max(len(str(c.value or '')) for c in col)+2))
    return target
