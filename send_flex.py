# -*- coding: utf-8 -*-
"""LINE Messaging API で Flex Message(カード型メッセージ)を送るスクリプト。

Flex Message は JSON でレイアウトを自由に組み立てられるリッチなメッセージ。

使い方:
    $env:LINE_CHANNEL_ACCESS_TOKEN = "xxxx"

    # 組み込みのカード(画像 + タイトル + 本文 + ボタン)を送る
    python send_flex.py <ユーザーID> [タイトル] [本文]

    # Flex Message Simulator で作った JSON ファイルを送る
    python send_flex.py <ユーザーID> <デザイン.json> [通知用テキスト]

    # 環境変数に入れた JSON を送る(Heroku などファイルを置きにくい環境向け)
    #   $env:FLEX_MESSAGE_JSON = '{"type":"bubble", ...}'
    python send_flex.py <ユーザーID> env [通知用テキスト]
    # 変数名を指定したい場合は env:変数名
    python send_flex.py <ユーザーID> env:WEATHER_FLEX [通知用テキスト]

Flex Message Simulator(プレビューを見ながらデザインできる公式ツール):
    https://developers.line.biz/flex-simulator/
"""

import json
import os
import sys

import requests

PUSH_API_URL = "https://api.line.me/v2/bot/message/push"

# デモ用のカード画像(LINE公式ドキュメントのサンプル画像)
HERO_IMAGE_URL = "https://scdn.line-apps.com/n/channel_devcenter/img/fx/01_1_cafe.png"


def build_flex_card(title: str, body_text: str) -> dict:
    """画像 + タイトル + 本文 + ボタンのカード(bubble)を組み立てる。"""
    return {
        "type": "bubble",
        # カード上部の画像
        "hero": {
            "type": "image",
            "url": HERO_IMAGE_URL,
            "size": "full",
            "aspectRatio": "20:13",
            "aspectMode": "cover",
        },
        # カード本体(縦並びのボックス)
        "body": {
            "type": "box",
            "layout": "vertical",
            "spacing": "md",
            "contents": [
                {
                    "type": "text",
                    "text": title,
                    "weight": "bold",
                    "size": "xl",
                    "wrap": True,
                },
                {
                    "type": "text",
                    "text": body_text,
                    "size": "sm",
                    "color": "#666666",
                    "wrap": True,
                },
            ],
        },
        # カード下部のボタン
        "footer": {
            "type": "box",
            "layout": "vertical",
            "contents": [
                {
                    "type": "button",
                    "style": "primary",
                    "action": {
                        "type": "uri",
                        "label": "詳しく見る",
                        "uri": "https://developers.line.biz/ja/docs/messaging-api/using-flex-messages/",
                    },
                }
            ],
        },
    }


def load_flex_from_file(json_path: str) -> dict:
    """Flex Message Simulator からコピーした JSON ファイルを読み込む。"""
    with open(json_path, encoding="utf-8") as f:
        return json.load(f)


def load_flex_from_env(env_name: str = "FLEX_MESSAGE_JSON") -> dict:
    """環境変数に入れた Flex Message の JSON 文字列を読み込む。

    Heroku などファイルを置きにくい環境向け。JSON の中身をまるごと
    環境変数に入れておく。

        heroku config:set FLEX_MESSAGE_JSON='{"type":"bubble", ...}'
    """
    raw = os.environ.get(env_name)
    if not raw:
        raise RuntimeError(f"環境変数 {env_name} が設定されていません")
    try:
        return json.loads(raw)
    except json.JSONDecodeError as e:
        raise RuntimeError(f"環境変数 {env_name} の JSON が不正です: {e}")


def send_flex_message(user_id: str, contents: dict, alt_text: str) -> None:
    """指定したユーザーに Flex Message をプッシュ送信する。

    contents: bubble または carousel の JSON(dict)
    alt_text: トーク一覧や通知に表示される代替テキスト(必須)
    """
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
                "type": "flex",
                "altText": alt_text,
                "contents": contents,
            }
        ],
    }

    response = requests.post(PUSH_API_URL, headers=headers, json=payload, timeout=10)

    if response.status_code == 200:
        print("Flex Message を送信しました")
    else:
        print(f"送信に失敗しました: {response.status_code}")
        print(response.text)
        response.raise_for_status()


def main() -> None:
    if len(sys.argv) < 2:
        print("使い方:")
        print("  組み込みカード : python send_flex.py <ユーザーID> [タイトル] [本文]")
        print("  JSONファイル   : python send_flex.py <ユーザーID> <デザイン.json> [通知用テキスト]")
        print("  環境変数のJSON : python send_flex.py <ユーザーID> env[:変数名] [通知用テキスト]")
        sys.exit(1)

    user_id = sys.argv[1]
    second = sys.argv[2] if len(sys.argv) > 2 else None

    # 2番目の引数の種類で JSON の読み込み元を切り替える
    if second and second.lower().endswith(".json"):
        # JSONファイルから読み込む
        contents = load_flex_from_file(second)
        alt_text = sys.argv[3] if len(sys.argv) > 3 else "メッセージが届いています"
    elif second and (second == "env" or second.startswith("env:")):
        # 環境変数から読み込む(Heroku 向け)。"env:変数名" で変数名を指定できる
        env_name = second.split(":", 1)[1] if ":" in second else "FLEX_MESSAGE_JSON"
        contents = load_flex_from_env(env_name)
        alt_text = sys.argv[3] if len(sys.argv) > 3 else "メッセージが届いています"
    else:
        title = sys.argv[2] if len(sys.argv) > 2 else "Flex Message のデモ"
        body_text = (
            sys.argv[3]
            if len(sys.argv) > 3
            else "これはカード型メッセージのサンプルです。画像・テキスト・ボタンを自由に組み合わせられます。"
        )
        contents = build_flex_card(title, body_text)
        alt_text = title

    send_flex_message(user_id, contents, alt_text)


if __name__ == "__main__":
    main()
