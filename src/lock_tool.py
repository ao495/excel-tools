import tkinter as tk
from tkinter import filedialog, scrolledtext, messagebox
import openpyxl
import os

class ExcelFormulaLockerApp:
    """
    Excelファイルの数式をロック／解除するGUIアプリケーション。
    """
    def __init__(self, root):
        """UIの初期化"""
        self.root = root
        self.root.title("数式ロック／解除ツール v1.1")
        self.root.geometry("600x400")

        self.file_path = None

        # --- メインフレーム ---
        main_frame = tk.Frame(root, padx=10, pady=10)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # --- ファイル選択エリア ---
        file_frame = tk.Frame(main_frame)
        file_frame.pack(fill=tk.X, pady=(0, 10))

        self.file_label = tk.Label(file_frame, text="ファイルが選択されていません", anchor="w", bg="white", relief="sunken")
        self.file_label.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=5)

        self.select_button = tk.Button(file_frame, text="ファイル選択", command=self.select_file)
        self.select_button.pack(side=tk.RIGHT, padx=(10, 0))

        # --- 操作ボタンエリア ---
        action_frame = tk.Frame(main_frame)
        action_frame.pack(fill=tk.X, pady=10)

        self.lock_button = tk.Button(action_frame, text="数式ロック🔒", command=self.lock_formulas, state=tk.DISABLED)
        self.lock_button.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=5)

        self.unlock_button = tk.Button(action_frame, text="数式解除🔓", command=self.unlock_formulas, state=tk.DISABLED)
        self.unlock_button.pack(side=tk.RIGHT, fill=tk.X, expand=True, ipady=5, padx=(10, 0))

        # --- ログエリア ---
        log_frame = tk.LabelFrame(main_frame, text="ログ")
        log_frame.pack(fill=tk.BOTH, expand=True)

        self.log_text = scrolledtext.ScrolledText(log_frame, wrap=tk.WORD, state=tk.DISABLED)
        self.log_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        self.log("アプリケーションを起動しました。")

    def log(self, message):
        """ログエリアにメッセージを追記する"""
        self.log_text.config(state=tk.NORMAL)
        self.log_text.insert(tk.END, f"{message}\n")
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)

    def select_file(self):
        """ファイル選択ダイアログを開き、選択されたファイルパスを処理する"""
        self.log("ファイル選択ダイアログを開きます。")
        filepath = filedialog.askopenfilename(
            title="Excelファイルを選択",
            filetypes=[("Excelファイル", "*.xlsx")]
        )
        if not filepath:
            self.log("ファイル選択がキャンセルされました。")
            return

        self.file_path = filepath
        self.file_label.config(text=os.path.basename(self.file_path))
        self.lock_button.config(state=tk.NORMAL)
        self.unlock_button.config(state=tk.NORMAL)
        self.log(f"ファイルを選択しました: {self.file_path}")

    def _process_excel(self, lock_mode):
        """Excelファイルのロック/解除処理を実行する共通メソッド"""
        if not self.file_path:
            self.log("エラー: ファイルが選択されていません。")
            messagebox.showwarning("警告", "先にファイルを選択してください。")
            return

        try:
            self.log(f"処理を開始します: {self.file_path}")
            workbook = openpyxl.load_workbook(self.file_path)
            processed_sheets_count = 0
            
            for sheet in workbook.worksheets:
                if sheet.sheet_state != 'visible':
                    self.log(f"シート「{sheet.title}」は非表示のため対象外です。")
                    continue

                processed_sheets_count += 1
                if lock_mode:
                    self.log(f"シート「{sheet.title}」の数式をロックします。")
                    formula_cells = 0
                    for row in sheet.iter_rows():
                        for cell in row:
                            if cell.data_type == 'f':
                                cell.protection = openpyxl.styles.Protection(locked=True)
                                formula_cells += 1
                            else:
                                cell.protection = openpyxl.styles.Protection(locked=False)
                    
                    sheet.protection.sheet = True
                    self.log(f"  -> {formula_cells}個の数式セルをロックし、シートを保護しました。")
                else:
                    self.log(f"シート「{sheet.title}」の全てのセルのロックを解除します。")
                    for row in sheet.iter_rows():
                        for cell in row:
                            cell.protection = openpyxl.styles.Protection(locked=False)
                    
                    sheet.protection.sheet = False
                    self.log("  -> シートの保護を解除しました。")

            if processed_sheets_count > 0:
                suffix = "_locked" if lock_mode else "_unlocked"
                base, ext = os.path.splitext(self.file_path)
                new_filepath = f"{base}{suffix}{ext}"
                workbook.save(new_filepath)
                self.log("----------------------------------------")
                self.log(f"処理したシート数: {processed_sheets_count}")
                self.log(f"処理が完了し、新しいファイルとして保存しました: {new_filepath}")
                messagebox.showinfo("完了", f"処理が完了しました。\n{processed_sheets_count}シートを処理し、\n{os.path.basename(new_filepath)}として保存しました。")
            else:
                self.log("処理対象のシートが見つかりませんでした。")
                messagebox.showinfo("情報", "処理対象の表示シートが見つかりませんでした。")

        except Exception as e:
            self.log(f"エラーが発生しました: {e}")
            messagebox.showerror("エラー", "処理中にエラーが発生しました。\n詳細はログを確認してください。")

    def lock_formulas(self):
        """数式セルをロックする処理"""
        self._process_excel(lock_mode=True)

    def unlock_formulas(self):
        """数式セルのロックを解除する処理"""
        self._process_excel(lock_mode=False)


if __name__ == "__main__":
    root = tk.Tk()
    app = ExcelFormulaLockerApp(root)
    root.mainloop()