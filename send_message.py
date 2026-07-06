# -*- coding: utf-8 -*-
"""LINE Messaging API でメッセージを送るシンプルなスクリプト。

使い方:
    1. LINE Developers コンソールでチャネルアクセストークンを取得する
       https://developers.line.biz/console/
    2. 環境変数を設定する
       $env:LINE_CHANNEL_ACCESS_TOKEN = "xxxx"   (PowerShell の場合)
    3. 実行する
       python send_message.py <送信先ユーザーID> "送りたいメッセージ"
"""

import os
import sys

import requests

PUSH_API_URL = "https://api.line.me/v2/bot/message/push"


def send_text_message(user_id: str, text: str) -> None:
    """指定したユーザーにテキストメッセージをプッシュ送信する。"""
    token = os.environ.get("LINE_CHANNEL_ACCESS_TOKEN")
    if not token:
        raise RuntimeError("環境変数 LINE_CHANNEL_ACCESS_TOKEN が設定されていません")

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {token}",
    }
    payload = {
        "to": user_id,
        "messages": [
            {
                "type": "text",
                "text": text,
            }
        ],
    }

    response = requests.post(PUSH_API_URL, headers=headers, json=payload, timeout=10)

    if response.status_code == 200:
        print("メッセージを送信しました")
    else:
        # エラー内容(トークン不正・ユーザーID不正など)を表示する
        print(f"送信に失敗しました: {response.status_code}")
        print(response.text)
        response.raise_for_status()


def main() -> None:
    if len(sys.argv) < 3:
        print("使い方: python send_message.py <ユーザーID> <メッセージ>")
        sys.exit(1)

    user_id = sys.argv[1]
    text = sys.argv[2]
    send_text_message(user_id, text)


if __name__ == "__main__":
    main()
