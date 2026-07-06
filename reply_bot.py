# -*- coding: utf-8 -*-
"""LINE Bot の Webhook サーバー(返事をする Bot)。

ユーザーが Bot にメッセージを送ると、LINE のサーバーがこのサーバーの
/callback にイベントを POST してくる。それを受け取って返事を返す。

使い方:
    1. 環境変数を設定する
       $env:LINE_CHANNEL_ACCESS_TOKEN = "xxxx"   (Messaging API設定タブ)
       $env:LINE_CHANNEL_SECRET = "xxxx"          (チャネル基本設定タブ)
    2. サーバーを起動する
       python reply_bot.py
    3. 別のターミナルで ngrok を起動して公開URLを作る
       ngrok http 5000
    4. LINE Developers コンソールの「Messaging API設定」で Webhook URL に
       https://xxxx.ngrok-free.app/callback を設定し、「Webhookの利用」をオンにする
"""

import base64
import hashlib
import hmac
import os
import random

import requests
from flask import Flask, abort, request

REPLY_API_URL = "https://api.line.me/v2/bot/message/reply"

app = Flask(__name__)


def verify_signature(body: bytes, signature: str) -> bool:
    """リクエストが本当に LINE から来たものかを署名で検証する。

    チャネルシークレットを鍵に本文の HMAC-SHA256 を計算し、
    X-Line-Signature ヘッダーと一致するか確かめる。
    """
    secret = os.environ["LINE_CHANNEL_SECRET"].encode("utf-8")
    digest = hmac.new(secret, body, hashlib.sha256).digest()
    expected = base64.b64encode(digest).decode("utf-8")
    return hmac.compare_digest(expected, signature)


def make_reply(user_text: str) -> str:
    """受け取ったメッセージに応じて返事の文章を作る(キーワード応答)。"""
    if "天気" in user_text:
        return "明日の天気予報は晴れです ☀️"
    if "おみくじ" in user_text:
        return f"今日の運勢は…「{random.choice(['大吉', '中吉', '小吉', '吉', '末吉'])}」です!"
    if "こんにちは" in user_text:
        return "こんにちは!何でも話しかけてください😊"
    # どのキーワードにも当てはまらなければおうむ返し
    return f"「{user_text}」と言いましたね!"


def send_reply(reply_token: str, text: str) -> None:
    """replyToken を使って返事を送る(返信は無料・トークンは1回だけ有効)。"""
    token = os.environ["LINE_CHANNEL_ACCESS_TOKEN"]
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {token}",
    }
    payload = {
        "replyToken": reply_token,
        "messages": [{"type": "text", "text": text}],
    }
    response = requests.post(REPLY_API_URL, headers=headers, json=payload, timeout=10)
    if response.status_code != 200:
        print(f"返信に失敗しました: {response.status_code} {response.text}")


@app.route("/callback", methods=["POST"])
def callback():
    # 1. 署名を検証(LINE 以外からの偽リクエストを弾く)
    signature = request.headers.get("X-Line-Signature", "")
    body = request.get_data()
    if not verify_signature(body, signature):
        abort(400, "署名が一致しません")

    # 2. イベントを処理
    events = request.get_json().get("events", [])
    for event in events:
        user_id = event.get("source", {}).get("userId", "(不明)")

        if event["type"] == "message" and event["message"]["type"] == "text":
            user_text = event["message"]["text"]
            print(f"[受信] userId={user_id} text={user_text}")
            send_reply(event["replyToken"], make_reply(user_text))

        elif event["type"] == "follow":
            # 友だち追加されたとき(方法B: ここで userId が取れる)
            print(f"[友だち追加] userId={user_id}")
            send_reply(event["replyToken"], "友だち追加ありがとうございます!")

    # LINE のサーバーには 200 を返せばOK
    return "OK"


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
