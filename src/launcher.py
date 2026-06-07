import tkinter as tk
from tkinter import filedialog, scrolledtext, messagebox, ttk
import os
import sys
import shutil
import json
from datetime import datetime
from pathlib import Path

# カラースキーム
COLORS = {
    "bg_primary": "#f5f5f5",
    "bg_secondary": "#ffffff",
    "bg_accent": "#e8f4f8",
    "text_primary": "#333333",
    "text_secondary": "#666666",
    "border": "#d0d0d0",
    "accent": "#0078d4",
    "success": "#107c10",
    "warning": "#ffb900",
}

BACKUP_DIR = ".backup"
MAX_BACKUPS = 3
CONFIG_FILENAME = ".excel_tools_config.json"
HOME_CONFIG_FILE = os.path.join(os.path.expanduser("~"), CONFIG_FILENAME)


class ExcelToolsLauncher:
    """複数のExcelツール機能を統合したランチャー"""

    def __init__(self, root):
        self.root = root
        self.root.title("Excel Tools - ツール集")
        self.root.geometry("750x680")
        self.root.configure(bg=COLORS["bg_primary"])
        self.file_path = None
        self.backup_file_path = None
        self.backup_folder = None

        self._load_config()
        self._setup_styles()
        self._build_ui()
        self.log("Excel Tools ランチャーを起動しました。")

    def _setup_styles(self):
        """TTK スタイル設定"""
        style = ttk.Style()
        style.theme_use("clam")

        # ボタンスタイル
        style.configure(
            "Primary.TButton",
            font=("Segoe UI", 10, "bold"),
            padding=10
        )
        style.map(
            "Primary.TButton",
            foreground=[("pressed", COLORS["accent"])],
        )

        # ツールボタンスタイル
        style.configure(
            "Tool.TButton",
            font=("Segoe UI", 10),
            padding=12
        )

        # ラベル
        style.configure(
            "Header.TLabel",
            font=("Segoe UI", 12, "bold"),
            background=COLORS["bg_primary"],
            foreground=COLORS["text_primary"]
        )

        style.configure(
            "Body.TLabel",
            font=("Segoe UI", 9),
            background=COLORS["bg_primary"],
            foreground=COLORS["text_secondary"]
        )

        # フレーム
        style.configure(
            "Card.TFrame",
            background=COLORS["bg_secondary"],
            relief="flat"
        )

    def _build_ui(self):
        """UI全体を構築"""
        # メインコンテナ
        main_container = ttk.Frame(self.root, padding="15")
        main_container.pack(fill=tk.BOTH, expand=True)

        # --- ヘッダー ---
        header_frame = ttk.Frame(main_container)
        header_frame.pack(fill=tk.X, pady=(0, 20))

        title_label = ttk.Label(
            header_frame,
            text="Excel Tools",
            style="Header.TLabel",
            font=("Segoe UI", 16, "bold")
        )
        title_label.pack(side=tk.LEFT)

        subtitle_label = ttk.Label(
            header_frame,
            text="Excelを整えるワンボタンツール集",
            style="Body.TLabel"
        )
        subtitle_label.pack(side=tk.LEFT, padx=(15, 0))

        # 設定ボタン
        settings_btn = ttk.Button(
            header_frame,
            text="⚙️ 設定",
            command=self.open_settings
        )
        settings_btn.pack(side=tk.RIGHT)

        # --- ファイル選択エリア ---
        file_card = ttk.Frame(main_container, style="Card.TFrame")
        file_card.pack(fill=tk.X, pady=(0, 15))

        file_label_header = ttk.Label(
            file_card,
            text="📁 Excelファイル",
            style="Header.TLabel",
            font=("Segoe UI", 11, "bold")
        )
        file_label_header.pack(anchor="w", padx=12, pady=(10, 5))

        file_inner_frame = ttk.Frame(file_card)
        file_inner_frame.pack(fill=tk.X, padx=12, pady=(0, 12))

        self.file_label = ttk.Label(
            file_inner_frame,
            text="ファイルが選択されていません",
            style="Body.TLabel",
            font=("Segoe UI", 10),
            foreground=COLORS["text_secondary"]
        )
        self.file_label.pack(side=tk.LEFT, fill=tk.X, expand=True)

        select_btn = ttk.Button(
            file_inner_frame,
            text="参照...",
            command=self.select_file,
            style="Primary.TButton"
        )
        select_btn.pack(side=tk.RIGHT, padx=(10, 0))

        # --- バックアップ復元エリア ---
        backup_frame = ttk.Frame(file_card)
        backup_frame.pack(fill=tk.X, padx=12, pady=(0, 12))

        self.restore_btn = ttk.Button(
            backup_frame,
            text="🔄 バージョンから復元",
            command=self.restore_from_backup,
            state=tk.DISABLED
        )
        self.restore_btn.pack(side=tk.LEFT, padx=(0, 5))

        # --- 機能選択エリア ---
        tools_card = ttk.Frame(main_container, style="Card.TFrame")
        tools_card.pack(fill=tk.BOTH, expand=False, pady=(0, 15))

        tools_label = ttk.Label(
            tools_card,
            text="🛠️ ツール選択",
            style="Header.TLabel",
            font=("Segoe UI", 11, "bold")
        )
        tools_label.pack(anchor="w", padx=12, pady=(10, 10))

        self.tool_buttons = {}
        tools_config = [
            ("🔒 数式ロック", "lock"),
            ("🔓 数式解除", "unlock"),
            ("📄 シート目次作成", "sheet_index"),
            ("🧹 空白行削除", "blank_remover"),
            ("🧬 重複削除", "duplicate_remover"),
            ("🖨 印刷設定統一", "print_settings"),
        ]

        tools_grid = ttk.Frame(tools_card)
        tools_grid.pack(fill=tk.BOTH, padx=12, pady=(0, 12))

        for idx, (label, tool_id) in enumerate(tools_config):
            btn = ttk.Button(
                tools_grid,
                text=label,
                command=lambda tid=tool_id: self.run_tool(tid),
                state=tk.DISABLED,
                style="Tool.TButton"
            )
            row = idx // 2
            col = idx % 2
            btn.grid(row=row, column=col, sticky="ew", padx=5, pady=5)
            self.tool_buttons[tool_id] = btn

        tools_grid.columnconfigure(0, weight=1)
        tools_grid.columnconfigure(1, weight=1)

        # --- ログエリア ---
        log_card = ttk.Frame(main_container, style="Card.TFrame")
        log_card.pack(fill=tk.BOTH, expand=True)

        log_label = ttk.Label(
            log_card,
            text="📋 ログ",
            style="Header.TLabel",
            font=("Segoe UI", 11, "bold")
        )
        log_label.pack(anchor="w", padx=12, pady=(10, 5))

        self.log_text = scrolledtext.ScrolledText(
            log_card,
            wrap=tk.WORD,
            state=tk.DISABLED,
            height=12,
            font=("Consolas", 9),
            bg=COLORS["bg_secondary"],
            fg=COLORS["text_secondary"],
            insertbackground=COLORS["accent"],
            relief="flat",
            borderwidth=1
        )
        self.log_text.pack(fill=tk.BOTH, expand=True, padx=12, pady=(0, 12))

    def log(self, message):
        """ログ追記"""
        self.log_text.config(state=tk.NORMAL)
        self.log_text.insert(tk.END, f"{message}\n")
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)

    def _get_config_file_path(self):
        """設定ファイルパスを取得（バックアップフォルダ優先）"""
        if self.backup_folder and os.path.isdir(self.backup_folder):
            return os.path.join(self.backup_folder, CONFIG_FILENAME)
        return HOME_CONFIG_FILE

    def _load_config(self):
        """設定ファイルを読み込む"""
        try:
            # バックアップフォルダの設定ファイルを優先
            backup_folder_config = os.path.join(self.backup_folder, CONFIG_FILENAME) if self.backup_folder else None

            # 優先順位で探索
            config_files_to_try = [
                backup_folder_config,  # バックアップフォルダ内
                HOME_CONFIG_FILE        # ホームディレクトリ
            ]

            for config_file in config_files_to_try:
                if config_file and os.path.exists(config_file):
                    with open(config_file, 'r', encoding='utf-8') as f:
                        config = json.load(f)
                        self.backup_folder = config.get("backup_folder")
                    return
        except Exception as e:
            print(f"設定読み込みエラー: {e}")

    def _save_config(self):
        """設定ファイルを保存"""
        try:
            config = {"backup_folder": self.backup_folder}
            config_file = self._get_config_file_path()

            # 保存先フォルダが存在することを確認
            config_dir = os.path.dirname(config_file)
            if config_dir:
                os.makedirs(config_dir, exist_ok=True)

            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, ensure_ascii=False, indent=2)
        except Exception as e:
            messagebox.showerror("エラー", f"設定保存に失敗しました: {e}")

    def open_settings(self):
        """設定ダイアログを開く"""
        settings_window = tk.Toplevel(self.root)
        settings_window.title("設定")
        settings_window.geometry("500x280")
        settings_window.resizable(False, False)

        # --- バックアップフォルダ設定 ---
        tk.Label(
            settings_window,
            text="バックアップフォルダ",
            font=("Segoe UI", 10, "bold")
        ).pack(anchor="w", padx=15, pady=(15, 5))

        folder_frame = ttk.Frame(settings_window)
        folder_frame.pack(fill=tk.X, padx=15, pady=(0, 15))

        folder_label = tk.Label(
            folder_frame,
            text=self.backup_folder or "（未設定）",
            font=("Segoe UI", 9),
            fg="#666",
            wraplength=350,
            justify="left"
        )
        folder_label.pack(side=tk.LEFT, fill=tk.X, expand=True)

        def select_backup_folder():
            folder = filedialog.askdirectory(title="バックアップフォルダを選択")
            if folder:
                self.backup_folder = folder
                folder_label.config(text=folder)
                self._save_config()
                self.log(f"✓ バックアップフォルダを設定: {folder}")

        select_folder_btn = ttk.Button(
            folder_frame,
            text="参照...",
            command=select_backup_folder
        )
        select_folder_btn.pack(side=tk.RIGHT, padx=(10, 0))

        # --- リセットボタン ---
        def reset_to_default():
            self.backup_folder = None
            self._save_config()
            folder_label.config(text="（未設定）")
            update_config_info()
            self.log("✓ バックアップフォルダをリセット")

        reset_btn = ttk.Button(
            settings_window,
            text="デフォルトに戻す",
            command=reset_to_default
        )
        reset_btn.pack(pady=10)

        # --- 設定ファイル保存先情報 ---
        def update_config_info():
            config_file = self._get_config_file_path()
            config_info_label.config(text=f"設定ファイル: {config_file}")

        config_info_label = tk.Label(
            settings_window,
            text="",
            font=("Segoe UI", 8),
            fg="#999"
        )
        config_info_label.pack(anchor="w", padx=15, pady=(10, 0))
        update_config_info()

    def _create_backup(self):
        """バックアップを作成し、最新 3 つだけ保持"""
        if not self.file_path or not os.path.exists(self.file_path):
            return

        # バックアップディレクトリ決定
        if self.backup_folder and os.path.isdir(self.backup_folder):
            # グローバル設定フォルダを使用
            backup_dir = self.backup_folder
        else:
            # デフォルト：ファイルと同じディレクトリ
            file_dir = os.path.dirname(self.file_path)
            backup_dir = os.path.join(file_dir, BACKUP_DIR)

        # バックアップディレクトリ作成
        os.makedirs(backup_dir, exist_ok=True)

        # バックアップファイル名生成（タイムスタンプ付き）
        base, ext = os.path.splitext(os.path.basename(self.file_path))
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_filename = f"{base}_backup_{timestamp}{ext}"
        backup_filepath = os.path.join(backup_dir, backup_filename)

        # バックアップコピー
        try:
            shutil.copy2(self.file_path, backup_filepath)
            self.backup_file_path = backup_filepath
            self.restore_btn.config(state=tk.NORMAL)
            self.log(f"✓ バックアップを作成しました: {backup_filename}")

            # 古いバックアップを削除（最新 3 つだけ保持）
            self._cleanup_old_backups(backup_dir, base)

        except Exception as e:
            self.log(f"❌ バックアップ作成に失敗: {e}")

    def _cleanup_old_backups(self, backup_dir, base_name):
        """古いバックアップを削除（最新 MAX_BACKUPS 個を保持）"""
        try:
            backup_files = sorted(
                [f for f in os.listdir(backup_dir) if f.startswith(f"{base_name}_backup_")],
                reverse=True
            )

            # 古いものを削除
            for old_backup in backup_files[MAX_BACKUPS:]:
                old_path = os.path.join(backup_dir, old_backup)
                os.remove(old_path)
                self.log(f"  古いバックアップを削除: {old_backup}")

        except Exception as e:
            self.log(f"⚠ クリーンアップ中にエラー: {e}")

    def restore_from_backup(self):
        """バックアップリストから復元"""
        if not self.file_path:
            messagebox.showwarning("警告", "ファイルを選択してください。")
            return

        # バックアップディレクトリ決定
        if self.backup_folder and os.path.isdir(self.backup_folder):
            backup_dir = self.backup_folder
        else:
            file_dir = os.path.dirname(self.file_path)
            backup_dir = os.path.join(file_dir, BACKUP_DIR)

        base, ext = os.path.splitext(os.path.basename(self.file_path))

        if not os.path.exists(backup_dir):
            messagebox.showinfo("情報", "バックアップが見つかりません。")
            return

        backup_files = sorted(
            [f for f in os.listdir(backup_dir) if f.startswith(f"{base}_backup_")],
            reverse=True
        )

        if not backup_files:
            messagebox.showinfo("情報", "バックアップが見つかりません。")
            return

        # 復元ダイアログ
        restore_window = tk.Toplevel(self.root)
        restore_window.title("バージョンから復元")
        restore_window.geometry("400x300")

        tk.Label(restore_window, text="復元するバージョンを選択:", font=("Segoe UI", 10)).pack(padx=10, pady=10)

        listbox = tk.Listbox(restore_window, font=("Consolas", 9), height=8)
        listbox.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))

        for backup_file in backup_files:
            listbox.insert(tk.END, backup_file)

        def do_restore():
            selection = listbox.curselection()
            if not selection:
                messagebox.showwarning("警告", "バージョンを選択してください。")
                return

            selected_backup = backup_files[selection[0]]
            backup_path = os.path.join(backup_dir, selected_backup)

            if messagebox.askyesno("確認", f"このバージョンから復元しますか？\n{selected_backup}"):
                try:
                    shutil.copy2(backup_path, self.file_path)
                    self.log(f"✓ 復元完了: {selected_backup}")
                    messagebox.showinfo("完了", "復元が完了しました。")
                    restore_window.destroy()
                except Exception as e:
                    messagebox.showerror("エラー", f"復元に失敗しました: {e}")

        restore_btn = tk.Button(restore_window, text="復元", command=do_restore, bg="#107c10", fg="white", font=("Segoe UI", 10, "bold"))
        restore_btn.pack(pady=10)

    def select_file(self):
        """ファイル選択"""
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

        # 全ボタンを有効化
        for btn in self.tool_buttons.values():
            btn.config(state=tk.NORMAL)

        # バックアップ作成
        self._create_backup()

        self.log(f"ファイルを選択しました: {self.file_path}")

    def run_tool(self, tool_id):
        """ツール実行"""
        if not self.file_path:
            messagebox.showwarning("警告", "先にファイルを選択してください。")
            return

        self.log(f"\n--- {tool_id} を実行開始 ---")

        try:
            if tool_id == "lock":
                self._run_lock_tool(lock_mode=True)
            elif tool_id == "unlock":
                self._run_lock_tool(lock_mode=False)
            elif tool_id == "sheet_index":
                self._run_sheet_index()
            elif tool_id == "blank_remover":
                self._run_blank_remover()
            elif tool_id == "duplicate_remover":
                self._run_duplicate_remover()
            elif tool_id == "print_settings":
                self._run_print_settings()
            else:
                self.log(f"❌ 不明なツール: {tool_id}")

        except Exception as e:
            self.log(f"❌ エラー発生: {e}")
            messagebox.showerror("エラー", f"処理中にエラーが発生しました。\n{e}")

    def _run_lock_tool(self, lock_mode):
        """既存の数式ロック/解除を実行"""
        try:
            import openpyxl

            workbook = openpyxl.load_workbook(self.file_path)
            processed_sheets = 0

            for sheet in workbook.worksheets:
                if sheet.sheet_state != 'visible':
                    self.log(f"  ⊘ シート「{sheet.title}」は非表示のため対象外")
                    continue

                processed_sheets += 1
                action = "ロック" if lock_mode else "解除"
                self.log(f"  シート「{sheet.title}」の数式を{action}します")

                formula_count = 0
                for row in sheet.iter_rows():
                    for cell in row:
                        if cell.data_type == 'f':
                            cell.protection = openpyxl.styles.Protection(locked=lock_mode)
                            formula_count += 1
                        else:
                            cell.protection = openpyxl.styles.Protection(locked=False)

                sheet.protection.sheet = lock_mode
                self.log(f"    -> {formula_count}個の数式セルを{action}しました")

            if processed_sheets > 0:
                suffix = "_locked" if lock_mode else "_unlocked"
                base, ext = os.path.splitext(self.file_path)
                new_filepath = f"{base}{suffix}{ext}"
                workbook.save(new_filepath)

                self.log("----------------------------------------")
                self.log(f"✓ 処理完了: {processed_sheets}シート処理済み")
                self.log(f"✓ 保存先: {os.path.basename(new_filepath)}")
                messagebox.showinfo("完了", f"処理が完了しました。\n{processed_sheets}シートを処理しました。")
            else:
                self.log("⊘ 処理対象のシートが見つかりませんでした。")

        except ImportError:
            self.log("❌ openpyxl をインストールしてください")
        except Exception as e:
            self.log(f"❌ エラー: {e}")
            raise

    def _run_sheet_index(self):
        """シート目次作成を実行"""
        try:
            from . import sheet_index
            messages = sheet_index.create_sheet_index(self.file_path)
            for msg in messages:
                self.log(msg)
            messagebox.showinfo("完了", "シート目次を作成しました。")
        except ImportError:
            from . import sheet_index as si
            messages = si.create_sheet_index(self.file_path)
            for msg in messages:
                self.log(msg)
            messagebox.showinfo("完了", "シート目次を作成しました。")
        except Exception as e:
            self.log(f"❌ エラー: {e}")
            messagebox.showerror("エラー", f"処理に失敗しました: {e}")

    def _run_blank_remover(self):
        """空白行削除を実行"""
        try:
            from . import blank_remover
            messages = blank_remover.remove_blank_rows(self.file_path)
            for msg in messages:
                self.log(msg)
            messagebox.showinfo("完了", "空白行を削除しました。")
        except Exception as e:
            self.log(f"❌ エラー: {e}")
            messagebox.showerror("エラー", f"処理に失敗しました: {e}")

    def _run_duplicate_remover(self):
        """重複削除を実行"""
        try:
            from . import duplicate_remover
            messages = duplicate_remover.remove_duplicate_rows(self.file_path)
            for msg in messages:
                self.log(msg)
            messagebox.showinfo("完了", "重複を削除しました。")
        except Exception as e:
            self.log(f"❌ エラー: {e}")
            messagebox.showerror("エラー", f"処理に失敗しました: {e}")

    def _run_print_settings(self):
        """印刷設定統一を実行"""
        try:
            from . import print_settings
            messages = print_settings.unify_print_settings(self.file_path)
            for msg in messages:
                self.log(msg)
            messagebox.showinfo("完了", "印刷設定を統一しました。")
        except Exception as e:
            self.log(f"❌ エラー: {e}")
            messagebox.showerror("エラー", f"処理に失敗しました: {e}")


def main():
    root = tk.Tk()
    app = ExcelToolsLauncher(root)
    root.mainloop()


if __name__ == "__main__":
    main()
