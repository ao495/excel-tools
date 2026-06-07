import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter


def create_sheet_index(file_path):
    """
    Excelファイルにシート目次を作成

    Args:
        file_path: 処理対象のExcelファイルパス

    Returns:
        処理結果メッセージのリスト
    """
    messages = []

    try:
        workbook = openpyxl.load_workbook(file_path)

        # 表示シートのみをリストアップ
        visible_sheets = [sheet.title for sheet in workbook.worksheets if sheet.sheet_state == 'visible']

        if not visible_sheets:
            messages.append("❌ 表示シートが見つかりません")
            return messages

        messages.append(f"シート目次を作成します（{len(visible_sheets)}シート）")

        # 目次シート作成（最初に挿入）
        index_sheet_name = "【目次】"

        # 既存の目次シートがあれば削除
        if index_sheet_name in workbook.sheetnames:
            del workbook[index_sheet_name]
            messages.append(f"  既存の目次シート「{index_sheet_name}」を削除しました")

        index_sheet = workbook.create_sheet(index_sheet_name, 0)

        # --- 目次シートの装飾 ---
        # ヘッダー
        header_cell = index_sheet['A1']
        header_cell.value = "シート一覧"
        header_cell.font = Font(name='Segoe UI', size=14, bold=True, color="FFFFFF")
        header_cell.fill = PatternFill(start_color="0078D4", end_color="0078D4", fill_type="solid")
        header_cell.alignment = Alignment(horizontal="center", vertical="center")
        index_sheet.row_dimensions[1].height = 25

        # 列幅設定
        index_sheet.column_dimensions['A'].width = 25
        index_sheet.column_dimensions['B'].width = 50

        # テーブルヘッダー
        header_row = 3
        headers = ["シート名", "説明"]
        header_fill = PatternFill(start_color="D9E8F5", end_color="D9E8F5", fill_type="solid")
        header_font = Font(bold=True, size=11)
        border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )

        for col_idx, header in enumerate(headers, 1):
            cell = index_sheet.cell(row=header_row, column=col_idx)
            cell.value = header
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center", vertical="center")
            cell.border = border

        # シート一覧をテーブルで表示
        row = header_row + 1
        for sheet_name in visible_sheets:
            # シート名
            cell_name = index_sheet.cell(row=row, column=1)
            cell_name.value = sheet_name
            cell_name.font = Font(color="0078D4", underline="single")
            cell_name.alignment = Alignment(horizontal="left", vertical="center")
            cell_name.border = border

            # 説明欄（空）
            cell_desc = index_sheet.cell(row=row, column=2)
            cell_desc.value = ""
            cell_desc.border = border

            row += 1

        # 最後のセルまで罫線を引く
        for r in range(header_row + 1, row):
            for col in range(1, 3):
                index_sheet.cell(row=r, column=col).border = border

        # ファイル保存
        workbook.save(file_path)
        messages.append(f"✓ シート目次を作成しました")
        messages.append(f"  - 目次シート名: 「{index_sheet_name}」")
        messages.append(f"  - シート数: {len(visible_sheets)}")

    except Exception as e:
        messages.append(f"❌ エラー: {e}")

    return messages
