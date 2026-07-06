# LINE Messaging API メッセージ送信スクリプト

LINE Messaging API を利用して、指定したユーザーにテキストメッセージをプッシュ送信するシンプルな Python スクリプトです。

公式 SDK は使わず、`requests` で API を直接呼び出す最小構成になっています。

## ファイル構成

| ファイル | 内容 |
|---|---|
| `send_message.py` | テキストメッセージ送信スクリプト |
| `send_flex.py` | Flex Message(カード型メッセージ)送信スクリプト |
| `requirements.txt` | 依存ライブラリ(`requests` のみ) |

## 動作環境

- Python 3.8 以上
- [requests](https://pypi.org/project/requests/)

## 事前準備

### 1. Messaging API チャネルの作成

1. [LINE Developers コンソール](https://developers.line.biz/console/) にログイン
2. プロバイダーを作成(既にあれば省略)
3. **Messaging API チャネル**を作成

### 2. チャネルアクセストークンの発行

1. 作成したチャネルの「**Messaging API設定**」タブを開く
2. 「**チャネルアクセストークン(長期)**」の「発行」をクリック
3. 表示されたトークンを控える

> ⚠️ トークンは第三者に知られないよう厳重に管理してください。コードやリポジトリに直接書かないでください。

### 3. 送信先ユーザーIDの取得

送信先は `U` で始まる33文字のユーザーID(例: `U4af4980629...`)で指定します。

> ⚠️ LINEアプリの友だち検索で使う「LINE ID」(`@xxxx`)とは**別物**です。ユーザーIDはチャネルごとに割り当てられる内部IDで、LINEアプリ上には表示されません。

#### 方法A: 自分のユーザーID(テスト用・一番簡単)

1. [LINE Developers コンソール](https://developers.line.biz/console/) で対象チャネルを開く
2. 「**チャネル基本設定**」タブを一番下までスクロール
3. 「**あなたのユーザーID**」欄の `U...` をコピー

これはコンソールにログインしている自分のアカウントのIDです。自分のスマホで Bot を友だち追加した上で(「Messaging API設定」タブの QR コードから追加)、このIDに送信すれば自分にメッセージが届きます。

#### 方法B: 他のユーザーのID(Webhook で受け取る)

任意のユーザーのIDを検索・取得する手段はありません。取得できるのは**そのユーザーが Bot にアクションを起こしたとき**だけです。

1. Webhook URL を設定したサーバーを用意する(ローカル開発では [ngrok](https://ngrok.com/) などで HTTPS の公開URLを作る)
2. ユーザーが Bot を**友だち追加**(`follow` イベント)または**メッセージを送信**(`message` イベント)すると、Webhook にイベントが届く
3. イベント内の `source.userId` がそのユーザーのID

```json
{
  "events": [
    {
      "type": "message",
      "source": { "type": "user", "userId": "U4af4980629..." }
    }
  ]
}
```

## インストール

```powershell
pip install -r requirements.txt
```

## 使い方

### 1. 環境変数にチャネルアクセストークンを設定

PowerShell の場合:

```powershell
$env:LINE_CHANNEL_ACCESS_TOKEN = "発行したチャネルアクセストークン"
```

コマンドプロンプト(cmd)の場合:

```bat
set LINE_CHANNEL_ACCESS_TOKEN=発行したチャネルアクセストークン
```

macOS / Linux の場合:

```bash
export LINE_CHANNEL_ACCESS_TOKEN="発行したチャネルアクセストークン"
```

### 2. メッセージを送信

```powershell
python send_message.py <ユーザーID> <メッセージ>
```

実行例:

```powershell
python send_message.py "U1234567890abcdef1234567890abcdef" "こんにちは!"
```

成功すると次のように表示されます:

```
メッセージを送信しました
```

### Flex Message(カード型メッセージ)を送る

```powershell
python send_flex.py <ユーザーID> [タイトル] [本文]
```

実行例:

```powershell
python send_flex.py "U1234..." "お知らせ" "明日は晴れの予報です!"
```

「画像 + タイトル + 本文 + ボタン」のカードが届きます。タイトル・本文を省略するとデモ用の文章が入ります。

#### レイアウトを自分でデザインする(Flex Message Simulator)

[Flex Message Simulator](https://developers.line.biz/flex-simulator/) を使うと、プレビューを見ながらGUIでカードをデザインできます。作ったデザインはJSONファイルに保存して、そのまま送信できます。

1. [Flex Message Simulator](https://developers.line.biz/flex-simulator/) を開く(LINE Developers のアカウントでログイン)
2. 上部の「**Showcase**」からテンプレートを選ぶ(レストラン、レシート、チケットなど)。ゼロから作るなら「**New**」
3. 左のプレビューで要素をクリック → 右のパネルでテキスト・色・画像URLなどを編集
4. できあがったら上部の「**</> View as JSON**」をクリック
5. 表示されたJSONを全部コピーして、このフォルダに `my_design.json` などの名前で保存(文字コードは UTF-8)
6. JSONファイルを指定して送信:

```powershell
python send_flex.py <ユーザーID> my_design.json "通知に表示するテキスト"
```

> 💡 コピーするJSONは `{"type": "bubble", ...}` または `{"type": "carousel", ...}` で始まる部分です。シミュレーターの「View as JSON」が表示するものをそのまま保存すればOKです。

#### JSONを環境変数から読み込む(Heroku 向け)

Heroku などファイルを置きにくい環境では、JSONの中身を**環境変数に入れて**送れます。引数に `env` を指定すると環境変数 `FLEX_MESSAGE_JSON` を読み込みます。

環境変数を設定する:

```powershell
# ローカル(PowerShell)。ファイルの中身をそのまま変数に入れる
$env:FLEX_MESSAGE_JSON = Get-Content sunny_weather.json -Raw
```

```bash
# Heroku。ファイルの中身を環境変数として登録する
heroku config:set FLEX_MESSAGE_JSON="$(cat sunny_weather.json)"
```

送信する:

```powershell
python send_flex.py <ユーザーID> env "明日の天気予報"
```

別の変数名を使いたい場合は `env:変数名` の形で指定します:

```powershell
python send_flex.py <ユーザーID> env:WEATHER_FLEX "明日の天気予報"
```

## トラブルシューティング

| エラー | 原因と対処 |
|---|---|
| `環境変数 LINE_CHANNEL_ACCESS_TOKEN が設定されていません` | 環境変数を設定してから実行してください |
| `401 Unauthorized` | トークンが間違っているか失効しています。再発行してください |
| `400 Bad Request`(`The user hasn't added the LINE Official Account as a friend` など) | 送信先ユーザーが Bot を友だち追加していません |
| `400 Bad Request`(`Invalid user ID` など) | ユーザーIDが間違っています。`U` で始まるIDを指定してください |
| `429 Too Many Requests` | 送信数の上限(無料プランの場合 月200通など)に達しています |

## Heroku へのデプロイ(返事Bot / `reply_bot.py`)

`reply_bot.py` の Webhook サーバーを、ngrok の代わりに Heroku 上で常時公開する手順です。

### デプロイ用ファイル

| ファイル | 役割 |
|---|---|
| `Procfile` | 起動コマンド。gunicorn で Flask アプリ(`reply_bot:app`)を起動する |
| `.python-version` | 使用する Python のバージョン(`3.12`) |
| `requirements.txt` | 本番用に `gunicorn` を追加済み |

### 手順

前提: [Heroku CLI](https://devcenter.heroku.com/articles/heroku-cli) をインストール済みで、`git` でコミット済みであること。

```powershell
# 1. ログイン
heroku login

# 2. アプリを作成(アプリ名は任意・全世界で一意)
heroku create your-app-name

# 3. 環境変数(チャネルアクセストークン・シークレット)を設定
heroku config:set LINE_CHANNEL_ACCESS_TOKEN="発行したチャネルアクセストークン"
heroku config:set LINE_CHANNEL_SECRET="チャネルシークレット"

# 4. デプロイ(現在のブランチを Heroku に push)
git push heroku main

# 5. 起動確認(ログを表示)
heroku logs --tail
```

### Webhook URL の設定

デプロイが成功すると `https://your-app-name.herokuapp.com` で公開されます。
LINE Developers コンソールの「**Messaging API設定**」→ Webhook URL に次を設定し、「Webhookの利用」をオンにします。

```
https://your-app-name.herokuapp.com/callback
```

> 💡 ローカルで試すときは ngrok(`ngrok http 5000`)、常時公開したいときは Heroku、と使い分けられます。

## 参考リンク

- [LINE Messaging API リファレンス(プッシュメッセージ)](https://developers.line.biz/ja/reference/messaging-api/#send-push-message)
- [LINE Developers コンソール](https://developers.line.biz/console/)
- [Heroku Dev Center — Python アプリのデプロイ](https://devcenter.heroku.com/categories/python-support)
