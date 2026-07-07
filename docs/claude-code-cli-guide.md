# Claude Code CLI 使い方ガイド

Claude Code（Anthropic公式CLIツール）の操作方法をまとめたガイドです。API/SDKではなく、ターミナルで使う **CLI版** の使い方に絞って解説します。

---

## 1. インストール

```bash
npm install -g @anthropic-ai/claude-code
```

- **Node.js**: v22以上を推奨
- `sudo npm install -g` は**使わない**こと（権限エラー・セキュリティリスクの原因になりやすい）
- インストールされる実体はネイティブバイナリで、実行時にNode.jsランタイムには依存しない
- 対応プラットフォーム：macOS（Intel/Apple Silicon）、Linux（x64/arm64、glibc/musl）、Windows（x64/arm64）
- Node.js不要のネイティブインストーラーも配布されている（https://claude.com/download）
- Windowsは `https://claude.ai/install.ps1` からPowerShell経由でも導入可能

---

## 2. 起動方法

```bash
claude                  # カレントディレクトリで新規セッション開始
claude --version        # バージョン確認
```

### セッションの再開

```bash
claude --resume         # 直前の会話を再開
claude -c               # --continue のエイリアス（直近セッションを継続）
claude --resume <id>    # セッションIDを指定して再開
```

### 作業ディレクトリの追加

```bash
claude --add-dir ../backend                      # 追加ディレクトリをコンテキストに含める
claude --add-dir ../backend --add-dir ~/configs  # 複数指定も可能
```
恒久的に設定したい場合は `settings.json` に `"additionalDirectories"` を追加する。

### 非対話（ヘッドレス）モード

スクリプトやCI向けに、対話せず結果だけを出力するモード。

```bash
claude -p "タスクの指示"                     # -p / --print で非対話実行
claude -p --output-format stream-json "..."  # 構造化JSON出力（CI/CD向け）
```

### モデル指定

```bash
claude --model <model-id>   # 使用するモデルを指定
```

### 権限確認をスキップする

```bash
claude --dangerously-skip-permissions
```
すべての権限確認をスキップする「YOLOモード」。**コンテナなど隔離された環境でのみ**使用すること。`--resume` で再開したセッションにはこのフラグは引き継がれないため、再指定が必要。

---

## 3. 基本操作（対話モード）

- メッセージを入力するとClaudeが読み取り→分析→応答する
- ファイルの**読み取り**はほぼ全ての権限モードで自由に行われる
- ファイルの**編集・コマンド実行**は権限モードに応じて確認が入る

### 権限モード（`Shift+Tab` で切り替え）

| モード | 内容 |
|---|---|
| default | 編集・コマンド実行の都度、確認を求める |
| acceptEdits | ファイル編集・作成・移動・コピーを自動承認 |
| plan | 読み取り専用。調査のみでファイル変更は行わない |
| auto | 停止せず自律実行。安全性分類器が各操作を検証 |
| bypassPermissions | すべての確認をスキップ |

作業ディレクトリ外への書き込みは、どのモードでも自動承認されない（安全装置）。

---

## 4. 主なスラッシュコマンド

### コンテキスト・会話管理
- `/clear` — 会話履歴を消去
- `/compact` — 履歴を要約して圧縮
- `/context` — 現在のコンテキスト使用量・トークン数を表示
- `/branch` — 現在の地点から会話を分岐
- `/rewind`（`Esc`を2回でも可） — 過去のチェックポイントに巻き戻し
- `/recall` — 過去の会話を検索

### モデル・推論設定
- `/model` — 使用モデルを切り替え
- `/effort` — 推論の強度（thinking量）を設定

### コードレビュー・品質
- `/diff` — ファイル差分を表示
- `/security-review` — セキュリティ観点でレビュー
- `/code-review` — バグ・改善点をレビュー
- `/simplify` — 変更箇所の簡潔化・重複排除
- `/autofix-pr` — CI失敗の自動修正

### 計画・実行モード
- `/plan` — 読み取り専用の計画モードに入る
- `/verify` — 変更が実際に機能するかをエンドツーエンドで検証

### 並列・非同期実行
- `/agents` — サブエージェントの確認・管理
- `/loop` — コマンドを一定間隔で繰り返し実行（例: `/loop 5m /foo`、デフォルト10分）

### プロジェクト設定・記憶
- `/memory` — `CLAUDE.md`（プロジェクトメモリ）を編集
- `/init` — `CLAUDE.md` を初期生成
- `/config` — 設定（settings.json）を開く
- `/permissions` — 権限を対話的に管理
- `/mcp` — MCPサーバーの追加・一覧・管理

### GitHub連携
- `/install-github-app` — GitHub Actions連携をセットアップ
- `/review` — GitHubのプルリクエストをレビュー

### システム・その他
- `/help` — 利用可能な全コマンドを表示
- `/doctor` — インストール・設定の診断
- `/cost` — トークン使用量・コストを表示
- `/keybindings` — キーバインドの設定を開く/作成

### カスタムスラッシュコマンド
`~/.claude/commands/` にMarkdownファイルを置くと、そのファイル名がそのまま新しいスラッシュコマンドになる（例: `ship.md` → `/ship`）。

`/` を入力するとコマンド一覧、続けて文字を入力すると絞り込み候補が出る。

---

## 5. キーボードショートカット

| キー | 動作 |
|---|---|
| `Shift+Tab` | 権限モードの切り替え（default → acceptEdits → plan → …） |
| `Esc` を2回 | 巻き戻し（rewind）モードに入り会話履歴をスクロール |
| `↑` / `↓` | 過去に入力したプロンプトの履歴移動（ディレクトリ単位） |
| `Ctrl+C` | 入力中のプロンプトを削除 |
| `Ctrl+R` | 過去のプロンプトをインクリメンタル検索 |
| `Ctrl+B` | 実行中のサブエージェントをバックグラウンド化 |

キーバインドは `~/.claude/keybindings.json` でカスタマイズ可能（単一キー・組み合わせ両対応、`/keybindings` から開ける）。

---

## 6. 設定ファイル

### `CLAUDE.md`（プロジェクトメモリ）

優先順位（先に見つかったものが優先）：
1. `.claude/CLAUDE.md`
2. `./CLAUDE.md`（プロジェクトルート）
3. `~/.claude/CLAUDE.md`（ユーザー全体）

用途：スタック構成、ビルド/テストコマンド、コーディング規約、注意事項など、セッション開始時に毎回読み込ませたい情報を書いておく。`/init` で雛形を自動生成できる。

### `settings.json`

- ユーザー全体: `~/.claude/settings.json`（ローカル上書き: `~/.claude/settings.local.json`）
- プロジェクト単位: `.claude/settings.json`（ローカル上書き: `.claude/settings.local.json`、通常gitignore対象）

主な設定項目：
- `permissions` — デフォルト権限モード、許可/拒否リスト
- `hooks` — ライフサイクルイベントに応じた自動実行コマンド
- `environment` — セッション用の環境変数

例：
```json
{
  "permissions": {
    "allow": ["Bash", "Read"],
    "deny": ["Email"]
  }
}
```

### フック（Hooks）

`SessionStart` / `PreToolUse` / `PostToolUse` / `UserPromptSubmit` / `Stop` などのイベントでシェルコマンドを自動実行できる。終了コード2を返すとその操作をブロックできる。

用途例：編集後の自動フォーマット、危険なコマンド（`git push`など）のブロック、セッション開始時の環境セットアップ。

---

## 7. よく使うワークフロー

### サブエージェントによる並列作業
`Task` ツールで別コンテキストのClaudeインスタンスを立ち上げ、独立したタスクを任せられる。明示的に並列実行を指示しないと逐次実行になりやすいので、並列化したい場合はプロンプトで明示する。

### MCPサーバー連携
```bash
claude mcp add <server-name>
claude mcp list
claude mcp remove <server-name>
```
外部ツール（課題管理、監視ダッシュボード、DBなど）と接続し、「JIRAのチケットを実装してGitHubにPRを作る」といった連携作業が可能。

### カスタムスキル
`~/.claude/skills/<skill-name>/`（または `.claude/skills/<skill-name>/`）に `SKILL.md` を置くことで、Claudeが状況に応じて自動的に呼び出す独自機能を追加できる。

### マルチディレクトリ / モノレポ
```bash
claude --add-dir ../backend --add-dir ../frontend
```

---

## 8. Tips

- **plan モード**：まず調査だけしたい時に。ファイル変更は一切行われない
- **acceptEdits**：内容に確信があり素早く反復したい時に
- **auto モード**：自律実行しつつ安全性分類器が危険操作（mainへのpush、本番デプロイ等）をブロック
- `/compact` はコンテキスト上限が近づいたときに古い履歴を要約し、セッションを継続させる
- 同じセッションはCLI・デスクトップアプリ・Web（claude.ai/code）・VS Code拡張・JetBrainsプラグイン間で引き継げる
- 詳細な最新情報は `claude --help` および公式ドキュメント https://code.claude.com/docs/ を参照
