"""
Excel Export Service
导出预算表和各类明细数据
"""
import io
from datetime import datetime
from typing import Dict, List, Any
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, Border, Side, PatternFill, NamedStyle
from openpyxl.utils import get_column_letter


class ExcelExportService:
    """Excel文档导出服务"""

    def __init__(self):
        self.workbook = None
        self.ws = None

    def create_workbook(self) -> Workbook:
        """创建工作簿"""
        self.workbook = Workbook()
        self.workbook.remove(self.workbook.active)
        return self.workbook

    def set_column_width(self, ws, column_letters: List[str], widths: List[float]) -> None:
        """设置列宽"""
        for letter, width in zip(column_letters, widths):
            ws.column_dimensions[letter].width = width

    def apply_header_style(self, cell, bold: bool = True, font_size: int = 11) -> None:
        """应用表头样式"""
        cell.font = Font(name='宋体', size=font_size, bold=bold)
        cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        cell.fill = PatternFill(start_color='D9E1F2', end_color='D9E1F2', fill_type='solid')
        cell.border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )

    def apply_cell_style(self, cell, font_size: int = 10) -> None:
        """应用单元格样式"""
        cell.font = Font(name='宋体', size=font_size)
        cell.alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
        cell.border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )

    def apply_money_style(self, cell, font_size: int = 10) -> None:
        """应用金额样式"""
        cell.font = Font(name='宋体', size=font_size)
        cell.alignment = Alignment(horizontal='right', vertical='center')
        cell.number_format = '#,##0.00'
        cell.border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )

    def add_title(self, ws, title: str, row: int = 1) -> None:
        """添加标题"""
        ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=10)
        cell = ws.cell(row=row, column=1, value=title)
        cell.font = Font(name='黑体', size=14, bold=True)
        cell.alignment = Alignment(horizontal='center', vertical='center')

    def export_budget_summary_sheet(self, budget_data: Dict[str, Any]) -> None:
        """导出预算汇总表"""
        ws = self.workbook.create_sheet("预算汇总", 0)

        # 标题
        self.add_title(ws, "预算汇总表")

        # 表头
        headers = ['序号', '类别', '明细', '金额(万元)', '备注']
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=3, column=col, value=header)
            self.apply_header_style(cell)

        # 数据
        row = 4
        idx = 1
        total = 0

        # 设备费
        equipment = budget_data.get('equipment', [])
        equipment_total = sum(float(eq.get('total_price', 0) or 0) for eq in equipment)
        if equipment_total > 0:
            ws.cell(row=row, column=1, value=idx)
            ws.cell(row=row, column=2, value="设备费")
            ws.cell(row=row, column=3, value="硬件设备采购")
            ws.cell(row=row, column=4, value=equipment_total)
            self.apply_money_style(ws.cell(row=row, column=4))
            row += 1
            idx += 1
            total += equipment_total

        # 数据费
        data_total = budget_data.get('data_total', 0)
        if data_total > 0:
            ws.cell(row=row, column=1, value=idx)
            ws.cell(row=row, column=2, value="数据费")
            ws.cell(row=row, column=3, value="数据采购及处理")
            ws.cell(row=row, column=4, value=data_total)
            self.apply_money_style(ws.cell(row=row, column=4))
            row += 1
            idx += 1
            total += data_total

        # AI模型费
        ai_model_total = budget_data.get('ai_model_total', 0)
        if ai_model_total > 0:
            ws.cell(row=row, column=1, value=idx)
            ws.cell(row=row, column=2, value="AI模型费")
            ws.cell(row=row, column=3, value="模型训练与推理")
            ws.cell(row=row, column=4, value=ai_model_total)
            self.apply_money_style(ws.cell(row=row, column=4))
            row += 1
            idx += 1
            total += ai_model_total

        # 定制软件费
        software_total = budget_data.get('software_total', 0)
        if software_total > 0:
            ws.cell(row=row, column=1, value=idx)
            ws.cell(row=row, column=2, value="定制软件费")
            ws.cell(row=row, column=3, value="软件开发与定制")
            ws.cell(row=row, column=4, value=software_total)
            self.apply_money_style(ws.cell(row=row, column=4))
            row += 1
            idx += 1
            total += software_total

        # 研发项目费
        rd_total = budget_data.get('rd_project_total', 0)
        if rd_total > 0:
            ws.cell(row=row, column=1, value=idx)
            ws.cell(row=row, column=2, value="研发项目费")
            ws.cell(row=row, column=3, value="研发投入")
            ws.cell(row=row, column=4, value=rd_total)
            self.apply_money_style(ws.cell(row=row, column=4))
            row += 1
            idx += 1
            total += rd_total

        # 总计
        row += 1
        ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=3)
        ws.cell(row=row, column=1, value="总计")
        ws.cell(row=row, column=4, value=total)
        self.apply_money_style(ws.cell(row=row, column=4))
        ws.cell(row=row, column=1).font = Font(name='宋体', size=11, bold=True)

        # 设置列宽
        self.set_column_width(ws, ['A', 'B', 'C', 'D', 'E'], [8, 15, 25, 15, 20])

    def export_equipment_sheet(self, equipment_list: List[Dict[str, Any]]) -> None:
        """导出设备明细表"""
        ws = self.workbook.create_sheet("设备明细")

        # 标题
        self.add_title(ws, "设备明细表")

        # 表头
        headers = [
            '序号', '设备名称', '设备类型', '关键星级', '采购方式',
            '单价(万元)', '总价(万元)', '供应商', '是否进口', '计划购置时间'
        ]
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=3, column=col, value=header)
            self.apply_header_style(cell)

        # 数据
        for row_idx, eq in enumerate(equipment_list, 4):
            ws.cell(row=row_idx, column=1, value=row_idx - 3)
            ws.cell(row=row_idx, column=2, value=eq.get('name', ''))
            ws.cell(row=row_idx, column=3, value=eq.get('equipment_type', ''))
            ws.cell(row=row_idx, column=4, value=eq.get('key_rating', ''))
            ws.cell(row=row_idx, column=5, value=eq.get('procurement_method', ''))

            unit_price = float(eq.get('unit_price', 0) or 0)
            ws.cell(row=row_idx, column=6, value=unit_price)
            self.apply_money_style(ws.cell(row=row_idx, column=6))

            total_price = float(eq.get('total_price', 0) or 0)
            ws.cell(row=row_idx, column=7, value=total_price)
            self.apply_money_style(ws.cell(row=row_idx, column=7))

            ws.cell(row=row_idx, column=8, value=eq.get('supplier', ''))
            ws.cell(row=row_idx, column=9, value="是" if eq.get('is_imported') else "否")

            planned_date = eq.get('planned_purchase_date')
            if planned_date:
                ws.cell(row=row_idx, column=10, value=str(planned_date))
            else:
                ws.cell(row=row_idx, column=10, value="")

            # 应用样式
            for col in range(1, 11):
                if col not in [6, 7]:
                    self.apply_cell_style(ws.cell(row=row_idx, column=col))

        # 设置列宽
        self.set_column_width(ws, list('ABCDEFGHIJ'), [6, 20, 12, 8, 12, 12, 12, 20, 8, 15])

    def export_data_cost_sheet(self, data_list: List[Dict[str, Any]]) -> None:
        """导出数据成本表"""
        ws = self.workbook.create_sheet("数据成本")

        # 标题
        self.add_title(ws, "数据成本明细表")

        # 表头
        headers = [
            '序号', '数据名称', '数据类型', '数据总量', '处理费(万元)',
            '购买费(万元)', '计算周期(天)', '周期数据量(GB)', '备注'
        ]
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=3, column=col, value=header)
            self.apply_header_style(cell)

        # 数据
        for row_idx, data in enumerate(data_list, 4):
            ws.cell(row=row_idx, column=1, value=row_idx - 3)
            ws.cell(row=row_idx, column=2, value=data.get('name', ''))
            ws.cell(row=row_idx, column=3, value=data.get('data_type', ''))
            ws.cell(row=row_idx, column=4, value=data.get('data_total', ''))

            processing_fee = float(data.get('processing_fee', 0) or 0)
            ws.cell(row=row_idx, column=5, value=processing_fee)
            self.apply_money_style(ws.cell(row=row_idx, column=5))

            purchase_fee = float(data.get('purchase_fee', 0) or 0)
            ws.cell(row=row_idx, column=6, value=purchase_fee)
            self.apply_money_style(ws.cell(row=row_idx, column=6))

            ws.cell(row=row_idx, column=7, value=data.get('compute_cycle_total_days', ''))
            ws.cell(row=row_idx, column=8, value=str(data.get('cycle_data_gb', '')))
            ws.cell(row=row_idx, column=9, value=data.get('description', ''))

            # 应用样式
            for col in range(1, 10):
                if col not in [5, 6]:
                    self.apply_cell_style(ws.cell(row=row_idx, column=col))

        # 设置列宽
        self.set_column_width(ws, list('ABCDEFGHI'), [6, 18, 12, 12, 12, 12, 12, 12, 20])

    def export_ai_model_sheet(self, ai_models: List[Dict[str, Any]]) -> None:
        """导出AI模型费用表"""
        ws = self.workbook.create_sheet("AI模型费用")

        # 标题
        self.add_title(ws, "AI模型费用明细表")

        # 表头
        headers = [
            '序号', '模型名称', '模型类型', '模型规模', '参数量',
            '功能类型', '预计费用(万元)', '备注'
        ]
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=3, column=col, value=header)
            self.apply_header_style(cell)

        # 数据
        for row_idx, model in enumerate(ai_models, 4):
            ws.cell(row=row_idx, column=1, value=row_idx - 3)
            ws.cell(row=row_idx, column=2, value=model.get('name', ''))
            ws.cell(row=row_idx, column=3, value=model.get('model_type', ''))
            ws.cell(row=row_idx, column=4, value=model.get('model_scale', ''))
            ws.cell(row=row_idx, column=5, value=model.get('parameter_count', ''))
            ws.cell(row=row_idx, column=6, value=model.get('function_type', ''))

            cost = float(model.get('estimated_cost', 0) or 0)
            ws.cell(row=row_idx, column=7, value=cost)
            self.apply_money_style(ws.cell(row=row_idx, column=7))

            ws.cell(row=row_idx, column=8, value=model.get('description', ''))

            # 应用样式
            for col in range(1, 9):
                if col != 7:
                    self.apply_cell_style(ws.cell(row=row_idx, column=col))

        # 设置列宽
        self.set_column_width(ws, list('ABCDEFGH'), [6, 18, 12, 12, 12, 12, 15, 20])

    def export_custom_software_sheet(self, software_list: List[Dict[str, Any]]) -> None:
        """导出定制软件表"""
        ws = self.workbook.create_sheet("定制软件")

        # 标题
        self.add_title(ws, "定制软件明细表")

        # 表头
        headers = ['序号', '软件名称', '软件类型', '功能描述', '预估费用(万元)']
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=3, column=col, value=header)
            self.apply_header_style(cell)

        # 数据
        for row_idx, sw in enumerate(software_list, 4):
            ws.cell(row=row_idx, column=1, value=row_idx - 3)
            ws.cell(row=row_idx, column=2, value=sw.get('name', ''))
            ws.cell(row=row_idx, column=3, value=sw.get('software_type', ''))
            ws.cell(row=row_idx, column=4, value=sw.get('description', ''))

            cost = float(sw.get('estimated_cost', 0) or 0)
            ws.cell(row=row_idx, column=5, value=cost)
            self.apply_money_style(ws.cell(row=row_idx, column=5))

            # 应用样式
            for col in range(1, 6):
                if col != 5:
                    self.apply_cell_style(ws.cell(row=row_idx, column=col))

        # 设置列宽
        self.set_column_width(ws, ['A', 'B', 'C', 'D', 'E'], [6, 20, 12, 40, 15])

    def export_rd_project_sheet(self, rd_projects: List[Dict[str, Any]]) -> None:
        """导出研发项目表"""
        ws = self.workbook.create_sheet("研发项目")

        # 标题
        self.add_title(ws, "研发项目明细表")

        # 表头
        headers = ['序号', '项目名称', '研发方向', '研发内容', '预期成果', '预估费用(万元)']
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=3, column=col, value=header)
            self.apply_header_style(cell)

        # 数据
        for row_idx, rd in enumerate(rd_projects, 4):
            ws.cell(row=row_idx, column=1, value=row_idx - 3)
            ws.cell(row=row_idx, column=2, value=rd.get('name', ''))
            ws.cell(row=row_idx, column=3, value=rd.get('research_direction', ''))
            ws.cell(row=row_idx, column=4, value=rd.get('research_content', ''))
            ws.cell(row=row_idx, column=5, value=rd.get('expected_result', ''))

            cost = float(rd.get('estimated_cost', 0) or 0)
            ws.cell(row=row_idx, column=6, value=cost)
            self.apply_money_style(ws.cell(row=row_idx, column=6))

            # 应用样式
            for col in range(1, 7):
                if col != 6:
                    self.apply_cell_style(ws.cell(row=row_idx, column=col))

        # 设置列宽
        self.set_column_width(ws, list('ABCDEF'), [6, 20, 15, 30, 30, 15])

    def export_to_bytes(self) -> bytes:
        """导出为字节流"""
        buffer = io.BytesIO()
        self.workbook.save(buffer)
        buffer.seek(0)
        return buffer.getvalue()

    def generate_budget_excel(self, project_data: Dict[str, Any]) -> bytes:
        """生成预算Excel文档"""
        self.create_workbook()

        # 预算汇总表
        budget_summary = project_data.get('budget_summary', {})
        self.export_budget_summary_sheet(budget_summary)

        # 设备明细表
        equipment = project_data.get('equipment', [])
        if equipment:
            self.export_equipment_sheet(equipment)

        # 数据成本表
        data_records = project_data.get('data_records', [])
        if data_records:
            self.export_data_cost_sheet(data_records)

        # AI模型费用表
        ai_models = project_data.get('ai_models', [])
        if ai_models:
            self.export_ai_model_sheet(ai_models)

        # 定制软件表
        custom_software = project_data.get('custom_software', [])
        if custom_software:
            self.export_custom_software_sheet(custom_software)

        # 研发项目表
        rd_projects = project_data.get('rd_projects', [])
        if rd_projects:
            self.export_rd_project_sheet(rd_projects)

        return self.export_to_bytes()


def export_project_to_excel(project_data: Dict[str, Any]) -> bytes:
    """导出项目预算为Excel文档"""
    service = ExcelExportService()
    return service.generate_budget_excel(project_data)
