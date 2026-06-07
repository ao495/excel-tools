import openpyxl


def _get_paper_size_name(paper_size):
    """ペーパーサイズのコード値を名前に変換"""
    paper_names = {
        1: "Letter",
        2: "A4",
        3: "A3",
        4: "A5",
        8: "B5",
        9: "B4",
    }
    return paper_names.get(paper_size, f"Code {paper_size}")


def _get_orientation_name(orientation):
    """向きのコード値を名前に変換"""
    return "縦（ポートレート）" if orientation == "portrait" else "横（ランドスケープ）"


def unify_print_settings(file_path):
    """
    最初のシートの印刷設定を、他の全シートに反映

    Args:
        file_path: 処理対象のExcelファイルパス

    Returns:
        処理結果メッセージのリスト
    """
    messages = []

    try:
        workbook = openpyxl.load_workbook(file_path)

        # テンプレートシート（最初の表示シート）を取得
        template_sheet = None
        for sheet in workbook.worksheets:
            if sheet.sheet_state == 'visible':
                template_sheet = sheet
                break

        if not template_sheet:
            messages.append("❌ テンプレートとなる表示シートが見つかりません")
            return messages

        messages.append(f"シート「{template_sheet.title}」の印刷設定をテンプレートとして使用します")

        # テンプレートシートの設定を取得
        template_page_setup = template_sheet.page_setup
        template_page_margins = template_sheet.page_margins
        template_print_options = template_sheet.print_options

        messages.append(f"  - ページサイズ: {_get_paper_size_name(template_page_setup.paperSize)}")
        messages.append(f"  - 向き: {_get_orientation_name(template_page_setup.orientation)}")
        messages.append(f"  - マージン: 左{template_page_margins.left}\" 右{template_page_margins.right}\"")

        processed_count = 0

        # 他の全シートに設定を反映
        for sheet in workbook.worksheets:
            if sheet.sheet_state != 'visible':
                messages.append(f"  ⊘ シート「{sheet.title}」は非表示のため対象外")
                continue

            if sheet is template_sheet:
                messages.append(f"  ✓ シート「{sheet.title}」はテンプレート（スキップ）")
                continue

            processed_count += 1
            messages.append(f"  シート「{sheet.title}」に反映中...")

            # ページ設定をコピー
            sheet.page_setup.paperSize = template_page_setup.paperSize
            sheet.page_setup.orientation = template_page_setup.orientation

            # マージンをコピー
            sheet.page_margins.left = template_page_margins.left
            sheet.page_margins.right = template_page_margins.right
            sheet.page_margins.top = template_page_margins.top
            sheet.page_margins.bottom = template_page_margins.bottom
            sheet.page_margins.header = template_page_margins.header
            sheet.page_margins.footer = template_page_margins.footer

            # ページオプションをコピー
            sheet.print_options.horizontalCentered = template_print_options.horizontalCentered
            sheet.print_options.verticalCentered = template_print_options.verticalCentered

            messages.append(f"    -> 設定を反映しました")

        # ファイル保存
        workbook.save(file_path)
        messages.append("----------------------------------------")
        messages.append(f"✓ 処理完了: {processed_count}シートに設定を反映しました")

    except Exception as e:
        messages.append(f"❌ エラー: {e}")

    return messages
