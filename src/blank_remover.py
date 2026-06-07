import openpyxl


def remove_blank_rows(file_path):
    """
    Excelファイルの全シートから空白行を削除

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

            # 空白行を特定（一番下から上へ削除）
            deleted_count = 0
            row = sheet.max_row

            while row > 0:
                # 行がすべて空かチェック
                is_empty = True
                for cell in sheet[row]:
                    if cell.value is not None:
                        is_empty = False
                        break

                if is_empty:
                    sheet.delete_rows(row, 1)
                    deleted_count += 1

                row -= 1

            if deleted_count > 0:
                messages.append(f"  -> {deleted_count}行削除しました")
                total_deleted += deleted_count
            else:
                messages.append(f"  -> 空白行はありませんでした")

        # ファイル保存
        workbook.save(file_path)
        messages.insert(0, f"空白行削除を実行します")
        messages.append("----------------------------------------")
        messages.append(f"✓ 処理完了: 合計 {total_deleted}行削除しました")

    except Exception as e:
        messages.append(f"❌ エラー: {e}")

    return messages
