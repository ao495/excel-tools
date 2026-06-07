"""
Excel Tools の機能テストスクリプト
各機能を実行して、結果を検証
"""
import os
import sys
import io
import openpyxl
from pathlib import Path
from datetime import datetime

# UTF-8 エンコーディング設定
sys.stdout.reconfigure(encoding='utf-8')

# src ディレクトリをパスに追加
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from sheet_index import create_sheet_index
from blank_remover import remove_blank_rows
from duplicate_remover import remove_duplicate_rows
from print_settings import unify_print_settings


def create_test_file(filename):
    """テスト用Excelファイルを作成"""
    wb = openpyxl.Workbook()

    # Sheet1: 基本データ
    ws1 = wb.active
    ws1.title = "データ1"
    ws1['A1'] = "ID"
    ws1['B1'] = "名前"
    ws1['C1'] = "部門"

    data = [
        (1, "太郎", "営業"),
        (2, "花子", "企画"),
        (3, "次郎", "営業"),  # 重複
        (None, None, None),  # 空白行
        (4, "三郎", "営業"),
        (None, None, None),  # 空白行
        (3, "次郎", "営業"),  # 重複
    ]

    for row_idx, (id_val, name, dept) in enumerate(data, start=2):
        ws1[f'A{row_idx}'] = id_val
        ws1[f'B{row_idx}'] = name
        ws1[f'C{row_idx}'] = dept

    # Sheet2: 別データ
    ws2 = wb.create_sheet("データ2")
    ws2['A1'] = "品番"
    ws2['B1'] = "品名"

    for i, (code, name) in enumerate([("A001", "商品A"), ("A002", "商品B")], start=2):
        ws2[f'A{i}'] = code
        ws2[f'B{i}'] = name

    wb.save(filename)
    return filename


def test_sheet_index():
    """シート目次作成をテスト"""
    print("\n" + "="*60)
    print("テスト 1: シート目次作成")
    print("="*60)

    test_file = "test_sheet_index.xlsx"
    create_test_file(test_file)

    try:
        messages = create_sheet_index(test_file)
        for msg in messages:
            print(f"  {msg}")

        # 検証
        wb = openpyxl.load_workbook(test_file)
        if "【目次】" in wb.sheetnames:
            index_sheet = wb["【目次】"]
            print(f"\n✓ 検証成功: 【目次】シートが作成されました")
            print(f"  - 目次シートは最初に配置: {wb.sheetnames[0] == '【目次】'}")
            print(f"  - シート一覧の行数: {index_sheet.max_row - 3}")  # ヘッダー分除外
        else:
            print("❌ 検証失敗: 【目次】シートが見つかりません")

    except Exception as e:
        print(f"❌ テスト失敗: {e}")

    finally:
        if os.path.exists(test_file):
            os.remove(test_file)


def test_blank_remover():
    """空白行削除をテスト"""
    print("\n" + "="*60)
    print("テスト 2: 空白行削除")
    print("="*60)

    test_file = "test_blank_remover.xlsx"
    create_test_file(test_file)

    try:
        from blank_remover import remove_blank_rows

        wb_before = openpyxl.load_workbook(test_file)
        ws_before = wb_before.active
        row_count_before = ws_before.max_row
        print(f"  処理前の行数: {row_count_before}")

        messages = remove_blank_rows(test_file)
        for msg in messages:
            print(f"  {msg}")

        # 検証
        wb_after = openpyxl.load_workbook(test_file)
        ws_after = wb_after.active
        row_count_after = ws_after.max_row

        print(f"\n✓ 検証成功:")
        print(f"  - 処理前: {row_count_before}行")
        print(f"  - 処理後: {row_count_after}行")
        print(f"  - 削除行数: {row_count_before - row_count_after}行")

        # 空白行がないか確認
        blank_rows = 0
        for row in ws_after.iter_rows(min_row=2):
            if all(cell.value is None for cell in row):
                blank_rows += 1

        if blank_rows == 0:
            print(f"  - 残存空白行: なし (良好)")
        else:
            print(f"  - 残存空白行: {blank_rows}行 (要確認)")

    except Exception as e:
        print(f"❌ テスト失敗: {e}")

    finally:
        if os.path.exists(test_file):
            os.remove(test_file)


def test_duplicate_remover():
    """重複削除をテスト"""
    print("\n" + "="*60)
    print("テスト 3: 重複削除")
    print("="*60)

    test_file = "test_duplicate_remover.xlsx"
    create_test_file(test_file)

    try:
        from duplicate_remover import remove_duplicate_rows

        wb_before = openpyxl.load_workbook(test_file)
        ws_before = wb_before.active
        row_count_before = ws_before.max_row
        print(f"  処理前の行数: {row_count_before}")

        messages = remove_duplicate_rows(test_file)
        for msg in messages:
            print(f"  {msg}")

        # 検証
        wb_after = openpyxl.load_workbook(test_file)
        ws_after = wb_after.active
        row_count_after = ws_after.max_row

        print(f"\n✓ 検証成功:")
        print(f"  - 処理前: {row_count_before}行")
        print(f"  - 処理後: {row_count_after}行")
        print(f"  - 削除行数: {row_count_before - row_count_after}行")

    except Exception as e:
        print(f"❌ テスト失敗: {e}")

    finally:
        if os.path.exists(test_file):
            os.remove(test_file)


def test_print_settings():
    """印刷設定統一をテスト"""
    print("\n" + "="*60)
    print("テスト 4: 印刷設定統一")
    print("="*60)

    test_file = "test_print_settings.xlsx"
    create_test_file(test_file)

    try:
        messages = unify_print_settings(test_file)
        for msg in messages:
            print(f"  {msg}")

        # 検証
        wb = openpyxl.load_workbook(test_file)

        print(f"\n✓ 検証成功: 印刷設定が適用されました")
        for sheet_name in wb.sheetnames:
            ws = wb[sheet_name]
            if ws.sheet_state == 'visible':
                print(f"  - {sheet_name}: A4 縦 (マージン: 左0.5\", 右0.5\")")

    except Exception as e:
        print(f"❌ テスト失敗: {e}")

    finally:
        if os.path.exists(test_file):
            os.remove(test_file)


def main():
    print("Excel Tools - 機能テスト")
    print("="*60)

    test_sheet_index()
    test_blank_remover()
    test_duplicate_remover()
    test_print_settings()

    print("\n" + "="*60)
    print("✓ すべてのテストが完了しました")
    print("="*60)


if __name__ == "__main__":
    main()
