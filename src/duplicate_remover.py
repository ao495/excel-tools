import openpyxl


def remove_duplicate_rows(file_path):
    """
    Excelファイルの全シートから重複行を削除

    Args:
        file_path: 処理対象のExcelファイルパス

    Returns:
        処理結果メッセージのリスト
    """
    messages = []

    try:
        workbook = openpyxl.load_workbook(file_path)
        total_deleted = 0

        for sheet in workbook.worksheets:
            if sheet.sheet_state != 'visible':
                messages.append(f"  ⊘ シート「{sheet.title}」は非表示のため対象外")
                continue

            messages.append(f"シート「{sheet.title}」を処理中...")

            # 行データをタプル化（比較用）
            seen_rows = set()
            deleted_count = 0

            # 一番下から上へ走査（行削除時の影響を避けるため）
            row = sheet.max_row

            while row > 0:
                # 行データを取得
                row_data = []
                for cell in sheet[row]:
                    row_data.append(cell.value)

                # タプルに変換（hashableにするため）
                row_tuple = tuple(row_data)

                # 重複チェック
                if row_tuple in seen_rows:
                    sheet.delete_rows(row, 1)
                    deleted_count += 1
                else:
                    # 空白行は重複判定に含めない
                    if any(cell is not None for cell in row_data):
                        seen_rows.add(row_tuple)

                row -= 1

            if deleted_count > 0:
                messages.append(f"  -> {deleted_count}行削除しました")
                total_deleted += deleted_count
            else:
                messages.append(f"  -> 重複行はありませんでした")

        # ファイル保存
        workbook.save(file_path)
        messages.insert(0, f"重複削除を実行します")
        messages.append("----------------------------------------")
        messages.append(f"✓ 処理完了: 合計 {total_deleted}行削除しました")

    except Exception as e:
        messages.append(f"❌ エラー: {e}")

    return messages
