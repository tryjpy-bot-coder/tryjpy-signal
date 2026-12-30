import os
import requests
import yfinance as yf
import pandas as pd

# 1. トルコリラ円の日足データを取得（直近3ヶ月分）
df = yf.download("TRYJPY=X", period="3mo", interval="1d", progress=False)
if df.empty or len(df) < 20:
    raise ValueError("データ取得に失敗しました")

# MultiIndex対策（yfinanceのバージョン差異を吸収）
if isinstance(df.columns, pd.MultiIndex):
    df.columns = df.columns.get_level_values(0)

# 2. ストキャスティクス (14, 3, 3) の fastD を計算
low14 = df["Low"].rolling(window=14).min()
high14 = df["High"].rolling(window=14).max()
fast_k = 100 * (df["Close"] - low14) / (high14 - low14)
fast_d = fast_k.rolling(window=3).mean()

df["fastD"] = fast_d
df = df.dropna()

# 確定した直近2日分の値（当日の未確定足を避けるため -2 と -3 を使用）
prev2_d = float(df["fastD"].iloc[-3])
prev_d = float(df["fastD"].iloc[-2])
prev_close = float(df["Close"].iloc[-2])
prev_date = df.index[-2].strftime("%Y-%m-%d")

print(f"[{prev_date}] 終値: {prev_close:.3f}円 | 2日前fastD: {prev2_d:.2f} -> 前日fastD: {prev_d:.2f}")

# 3. 20下抜け初日判定
if prev2_d > 20 and prev_d <= 20:
    msg = (
        f"🚨 **TRY/JPY 買い増しシグナル発生！**\n"
        f"・日付：{prev_date}\n"
        f"・終値：{prev_close:.3f} 円\n"
        f"・fastD：{prev2_d:.1f} → **{prev_d:.1f}**（20下抜け初日）\n"
        f"・目安：LION FX / トライオートFX で **`20`（2万通貨）** を発注"
    )
    print(msg)

    # Discord Webhookへ送信（設定されている場合）
    webhook_url = os.environ.get("DISCORD_WEBHOOK_URL")
    if webhook_url:
        requests.post(webhook_url, json={"content": msg}, timeout=10)
else:
    print("シグナルなし（待機）")
requests.post(os.environ["DISCORD_WEBHOOK_URL"], json={"content": "🔔 テスト通知：GitHub ActionsからDiscordへの連携は正常です！"})
