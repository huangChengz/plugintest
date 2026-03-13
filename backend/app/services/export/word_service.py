"""
Word Export Service
根据文档格式要求生成Word文档
"""
import io
from datetime import datetime
from typing import Dict, List, Any
from docx import Document
from docx.shared import Pt, Inches, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml.ns import qn


class WordExportService:
    """Word文档导出服务"""

    def __init__(self):
        self.doc = None

    def create_document(self) -> Document:
        """创建Word文档并设置样式"""
        self.doc = Document()

        # 设置文档默认字体和行距
        style = self.doc.styles['Normal']
        font = style.font
        font.name = '宋体'
        font.size = Pt(12)  # 四号约等于12pt

        # 设置默认段落格式
        paragraph_format = style.paragraph_format
        paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
        paragraph_format.line_spacing = Pt(28)  # 行距固定值28磅

        return self.doc

    def set_paragraph_format(self, paragraph: Any, level: int = 0) -> None:
        """设置段落格式"""
        # 设置行距固定值28磅
        paragraph_format = paragraph.paragraph_format
        paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
        paragraph_format.line_spacing = Pt(28)

        # 二级标题及以下需要首行缩进
        if level >= 2:
            paragraph_format.first_line_indent = Inches(0.3)

    def add_main_title(self, title: str, organization: str = "崖州湾国家实验室", date_str: str = None) -> None:
        """添加主标题页"""
        if date_str is None:
            date_str = datetime.now().strftime("%Y年%m月")

        # 主标题 - 全页居中，黑体20号，加粗，不倾斜
        title_paragraph = self.doc.add_paragraph()
        title_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = title_paragraph.add_run(title)
        run.font.name = '黑体'
        run.font.size = Pt(20)
        run.font.bold = True
        run.font.italic = False

        # 申报单位和日期 - 宋体四号，不加粗，不倾斜
        subtitle_paragraph = self.doc.add_paragraph()
        subtitle_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER

        # 申报单位
        run_org = subtitle_paragraph.add_run(f"申报单位：{organization}\n")
        run_org.font.name = '宋体'
        run_org.font.size = Pt(12)  # 四号
        run_org.font.bold = False
        run_org.font.italic = False

        # 日期
        run_date = subtitle_paragraph.add_run(f"日期：{date_str}")
        run_date.font.name = '宋体'
        run_date.font.size = Pt(12)  # 四号
        run_date.font.bold = False
        run_date.font.italic = False

    def add_page_break(self) -> None:
        """添加分页符"""
        self.doc.add_page_break()

    def add_heading(self, text: str, level: int = 1) -> None:
        """添加标题"""
        heading = self.doc.add_heading(text, level=level)

        # 设置标题格式
        for run in heading.runs:
            if level == 1:
                # 一级标题：黑体加粗 小二 居中
                run.font.name = '黑体'
                run.font.size = Pt(22)  # 小二
                run.font.bold = True
                run.font.italic = False
                heading.alignment = WD_ALIGN_PARAGRAPH.CENTER
            else:
                # 二级至六级标题：宋体加粗 四号
                run.font.name = '宋体'
                run.font.size = Pt(12)  # 四号
                run.font.bold = True
                run.font.italic = False

        # 设置行距和缩进
        self.set_paragraph_format(heading, level)

    def add_paragraph(self, text: str, bold: bool = False) -> None:
        """添加正文段落"""
        para = self.doc.add_paragraph(text)
        self.set_paragraph_format(para)

        for run in para.runs:
            run.font.name = '宋体'
            run.font.size = Pt(12)  # 四号
            run.font.bold = bold
            run.font.italic = False

    def add_table(self, data: List[List[str]], headers: List[str] = None) -> None:
        """添加表格"""
        if not data:
            return

        if headers:
            table = self.doc.add_table(rows=1, cols=len(headers))
            table.style = 'Table Grid'

            # 添加表头
            header_cells = table.rows[0].cells
            for i, header in enumerate(headers):
                header_cells[i].text = header
                for para in header_cells[i].paragraphs:
                    para.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
                    para.paragraph_format.line_spacing = Pt(20)
                    for run in para.runs:
                        run.font.name = '宋体'
                        run.font.size = Pt(10)
                        run.font.bold = True

            # 添加数据行
            for row_data in data:
                row_cells = table.add_row().cells
                for i, cell_data in enumerate(row_data):
                    row_cells[i].text = str(cell_data) if cell_data is not None else ""
                    for para in row_cells[i].paragraphs:
                        para.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
                        para.paragraph_format.line_spacing = Pt(20)
                        for run in para.runs:
                            run.font.name = '宋体'
                            run.font.size = Pt(10)
        else:
            # 无表头，直接添加数据
            table = self.doc.add_table(rows=len(data), cols=len(data[0]))
            table.style = 'Table Grid'

            for i, row_data in enumerate(data):
                row_cells = table.rows[i].cells
                for j, cell_data in enumerate(row_data):
                    row_cells[j].text = str(cell_data) if cell_data is not None else ""

    def export_to_bytes(self) -> bytes:
        """导出为字节流"""
        buffer = io.BytesIO()
        self.doc.save(buffer)
        buffer.seek(0)
        return buffer.getvalue()

    def generate_project_report(self, project_data: Dict[str, Any]) -> bytes:
        """生成项目可行性研究报告"""
        self.create_document()

        # 主标题
        self.add_main_title(
            title="人工智能赋能生物育种应用场景项目 可行性研究报告",
            organization=project_data.get("organization", "崖州湾国家实验室"),
            date_str=project_data.get("date", datetime.now().strftime("%Y年%m月"))
        )

        self.add_page_break()

        # 项目概述
        self.add_heading("一、项目概述", level=2)
        self.add_paragraph(f"项目名称：{project_data.get('name', '')}")
        self.add_paragraph(f"项目描述：{project_data.get('description', '')}")

        self.add_page_break()

        # 场景分析
        self.add_heading("二、场景分析", level=2)
        scenes = project_data.get('scenes', [])
        if scenes:
            for idx, scene in enumerate(scenes, 1):
                self.add_heading(f"2.{idx} {scene.get('name', '')}", level=3)
                self.add_paragraph(f"场景描述：{scene.get('description', '')}")
                self.add_paragraph(f"数据类型：{scene.get('data_type', '')}")
                self.add_paragraph(f"数据总量：{scene.get('data_total_tb', '')} TB")

        self.add_page_break()

        # 设备需求
        self.add_heading("三、设备需求", level=2)
        equipment = project_data.get('equipment', [])
        if equipment:
            equipment_data = []
            for eq in equipment:
                equipment_data.append([
                    eq.get('name', ''),
                    eq.get('equipment_type', ''),
                    str(eq.get('total_price', 0)),
                    eq.get('supplier', ''),
                    eq.get('procurement_method', '')
                ])
            self.add_table(
                equipment_data,
                ['设备名称', '设备类型', '总价(万元)', '供应商', '采购方式']
            )

        self.add_page_break()

        # 数据需求
        self.add_heading("四、数据需求", level=2)
        data_records = project_data.get('data_records', [])
        if data_records:
            data_list = []
            for data in data_records:
                total_cost = float(data.get('processing_fee', 0) or 0) + float(data.get('purchase_fee', 0) or 0)
                data_list.append([
                    data.get('name', ''),
                    data.get('data_type', ''),
                    data.get('data_total', ''),
                    str(total_cost)
                ])
            self.add_table(
                data_list,
                ['数据名称', '数据类型', '数据总量', '费用(万元)']
            )

        self.add_page_break()

        # AI模型
        self.add_heading("五、AI模型", level=2)
        ai_models = project_data.get('ai_models', [])
        if ai_models:
            model_data = []
            for model in ai_models:
                model_data.append([
                    model.get('name', ''),
                    model.get('model_type', ''),
                    model.get('model_scale', ''),
                    str(model.get('estimated_cost', 0))
                ])
            self.add_table(
                model_data,
                ['模型名称', '模型类型', '模型规模', '预计费用(万元)']
            )

        self.add_page_break()

        # 定制软件
        self.add_heading("六、定制软件", level=2)
        custom_software = project_data.get('custom_software', [])
        if custom_software:
            software_data = []
            for sw in custom_software:
                software_data.append([
                    sw.get('name', ''),
                    sw.get('software_type', ''),
                    sw.get('description', ''),
                    str(sw.get('estimated_cost', 0))
                ])
            self.add_table(
                software_data,
                ['软件名称', '软件类型', '功能描述', '预估费用(万元)']
            )

        self.add_page_break()

        # 研发项目
        self.add_heading("七、研发项目", level=2)
        rd_projects = project_data.get('rd_projects', [])
        if rd_projects:
            rd_data = []
            for rd in rd_projects:
                rd_data.append([
                    rd.get('name', ''),
                    rd.get('research_direction', ''),
                    rd.get('research_content', ''),
                    str(rd.get('estimated_cost', 0))
                ])
            self.add_table(
                rd_data,
                ['项目名称', '研发方向', '研发内容', '预估费用(万元)']
            )

        self.add_page_break()

        # 预算汇总
        self.add_heading("八、预算汇总", level=2)
        budget = project_data.get('budget_summary', {})
        self.add_paragraph(f"设备费用：{budget.get('equipment_total', 0)} 万元")
        self.add_paragraph(f"数据费用：{budget.get('data_total', 0)} 万元")
        self.add_paragraph(f"AI模型费用：{budget.get('ai_model_total', 0)} 万元")
        self.add_paragraph(f"定制软件费用：{budget.get('software_total', 0)} 万元")
        self.add_paragraph(f"研发项目费用：{budget.get('rd_project_total', 0)} 万元")
        self.add_paragraph(f"总计：{budget.get('grand_total', 0)} 万元")

        return self.export_to_bytes()


def export_project_to_word(project_data: Dict[str, Any]) -> bytes:
    """导出项目报告为Word文档"""
    service = WordExportService()
    return service.generate_project_report(project_data)
