# 日本語「AI臭除去・自然化」Agent Skill 7種 実践ベンチマーク（2026年12月）

[中文完整版 (README.md)](./README.md)

2026年12月時点で公開されている日本語推敲系 Agent Skill 7種（すべて MIT License）を、同じ2本のテスト原稿にかけて比較した記録です。

- 計測日: 2026-12-11
- 実行方法: 7つの隔離セッションで各 Skill 単体のみを読み込み、付属スクリプトまで含めて通常手順どおりリライトしたうえで、4種類の検査ツールで全14本の出力を横断計測しました。
- 注意点: 本リポジトリにはオリジナルのテスト原稿、リライト出力、横断計測スクリプトのみを置いています。各 Skill の本体ファイルやモデルは再配布していません。結果は計測日時点の版・サンプル・実行モデルでの一例です。

---

## 対象とした7つの Skill

導入する場合は各プロジェクトの公式リポジトリを参照してください。

| Skill | 公式リポジトリ | 検証版 | 特徴 | 追加依存 |
| :--- | :--- | :--- | :--- | :--- |
| **yomiyasu** | [nanaism/yomiyasu](https://github.com/nanaism/yomiyasu) | v3.5.1 | `lint` / `diff` / `check` / `verify` の厳密な意味保持ループ | なし（標準ライブラリのみ） |
| **natural-japanese** | [coji/natural-japanese](https://github.com/coji/natural-japanese) | v2.0.0 | 実務文書向けルール + 形態素 lint + `calques` / `newfacts` | `sudachipy`, `sudachidict_core` |
| **kusami-nuki** | [aoiro-labo/kusami-nuki](https://github.com/aoiro-labo/kusami-nuki) | v2.37.0 | AI臭・キモさ・蛇足の5層判定 + 削りすぎ上限 + 検査スクリプト5本 | なし（標準ライブラリのみ） |
| **akapen** | [setsuna-lab/akapen](https://github.com/setsuna-lab/akapen) | v1.5.0 | ローカル ONNX モデルによる0〜100採点 + 文ごとのAI寄与診断 | `onnxruntime`, `tokenizers`, `huggingface_hub`, `numpy` + 約406MBモデル |
| **stop-ai-slop-jp** | [iKora128/stop-ai-slop-jp](https://github.com/iKora128/stop-ai-slop-jp) | main | 立場・主体性優先ルール + 5軸自己採点 + 禁止構造/語彙集 | なし |
| **humanizer-ja** | [gonta223/humanizer-ja](https://github.com/gonta223/humanizer-ja) | v1.2.1 | 単一ファイル30項目のチェックリスト + 3段階セルフ監査 | なし |
| **humanizer-ja-editor** | [Eonshore/humanizer-ja-editor](https://github.com/Eonshore/humanizer-ja-editor) | v0.8.0 | 保真契約 + 場面別リファレンス + `protect_audit.py` | なし（標準ライブラリのみ） |

---

## テスト原稿（オリジナル作成）

- サンプルA（技術振り返り・695字）: [`samples/sample_a_tech.md`](./samples/sample_a_tech.md)  
  「意思決定OS」「静かに壊れる」「解像度が一段上がる」「太字ラベル箇条書き」「60秒側に倒す」「地味に効く」などの典型表現を入れつつ、9個の事実アンカー（数値・`retry_limit=3`・未承認リスク・意図的な日付の矛盾）を保持できるかも確認しています。
- サンプルB（個人ブログ・エッセイ・545字）: [`samples/sample_b_essay.md`](./samples/sample_b_essay.md)  
  「現代のビジネス環境において〜」「泥臭い営みの手触り——」「メリットもデメリットもあり〜」「いかがでしたでしょうか？」といった定型構造に対し、作者の愚痴や実数（1か月・11時間・週2〜3回）を残したまま自然化できるかを見ました。

---

## 横断スコア一覧

[`scripts/cross_score.py`](./scripts/cross_score.py) による実測値です。全7種とも、両サンプルで**事実アンカーの欠落は0件**でした。

### サンプルA（技術記事・原文695字）

| Skill | 出力 | 文字数 | 欠落 | `yomi` | `nj` | `kusa` | `akapen` 点 / logit | 所感 |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **原文** | [sample_a_tech.md](./samples/sample_a_tech.md) | 695 | 0 | 14 | 3 | 36 | 0.0 / -12.07 | 典型的なAI技術文 |
| **kusami-nuki** | [out_kusami-nuki_a.md](./outputs/out_kusami-nuki_a.md) | 465 | 0 | 3 | 1 | **2** | 0.1 / -6.62 | 最も引き締まり、実務の振り返りとして自然 |
| **stop-ai-slop-jp** | [out_stop-ai-slop-jp_a.md](./outputs/out_stop-ai-slop-jp_a.md) | 474 | 0 | **0** | 1 | 3 | 0.0 / -8.17 | Zenn風の自然な語り口。ただし理由を少し補筆 |
| **humanizer-ja-editor** | [out_humanizer-ja-editor_a.md](./outputs/out_humanizer-ja-editor_a.md) | 580 | 0 | 6 | 1 | 16 | 0.0 / -8.91 | 堅実でブレがないが、太字ラベル箇条書きは残存 |
| **yomiyasu** | [out_yomiyasu_a.md](./outputs/out_yomiyasu_a.md) | 643 | 0 | 2 | 1 | 5 | 0.1 / -6.86 | 意味ズレ皆無で極めて堅牢。削減は控えめ |
| **natural-japanese** | [out_natural-japanese_a.md](./outputs/out_natural-japanese_a.md) | 606 | 0 | 5 | 1 | 17 | 0.0 / -9.45 | 事実保持は強いが、太字箇条書きや結びが残る |
| **humanizer-ja** | [out_humanizer-ja_a.md](./outputs/out_humanizer-ja_a.md) | 662 | 0 | 1 | 1 | 5 | 0.0 / -11.83 | 読みやすい一方、末尾に原文外の所感を1段落追加 |
| **akapen** | [out_akapen_a.md](./outputs/out_akapen_a.md) | 488 | 0 | 1 | 1 | **1** | **41.2 / -0.35** | スコアは跳ねるが「為」「予め」「訳」など硬めの漢字表記へ寄る |

### サンプルB（ブログ・エッセイ・原文545字）

| Skill | 出力 | 文字数 | 欠落 | `yomi` | `nj` | `kusa` | `akapen` 点 / logit | 所感 |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **原文** | [sample_b_essay.md](./samples/sample_b_essay.md) | 545 | 0 | 11 | 5 | 21 | 0.0 / -10.12 | 典型的なAIエッセイ |
| **stop-ai-slop-jp** | [out_stop-ai-slop-jp_b.md](./outputs/out_stop-ai-slop-jp_b.md) | 479 | 0 | **0** | 1 | 6 | 0.0 / -11.29 | 人が書いた温度感が最上位。立場を少し補筆する傾向あり |
| **kusami-nuki** | [out_kusami-nuki_b.md](./outputs/out_kusami-nuki_b.md) | 277 | 0 | 1 | **0** | **0** | 0.0 / -9.79 | 冒頭と結びの定型を思い切り削り、事実と本音だけを残す |
| **humanizer-ja-editor** | [out_humanizer-ja-editor_b.md](./outputs/out_humanizer-ja-editor_b.md) | 280 | 0 | 3 | 3 | 7 | 0.0 / -9.30 | 増補ゼロで無駄をきれいに整理。意外と切れ味がよい |
| **humanizer-ja** | [out_humanizer-ja_b.md](./outputs/out_humanizer-ja_b.md) | 388 | 0 | 1 | 1 | 5 | 0.0 / -9.43 | 読み口が軽い。末尾に控えめな個人所感を補足 |
| **akapen** | [out_akapen_b.md](./outputs/out_akapen_b.md) | 402 | 0 | **0** | 1 | **0** | 0.0 / -9.06 | 整うが、汎用的な結びと「所」表記が残った |
| **natural-japanese** | [out_natural-japanese_b.md](./outputs/out_natural-japanese_b.md) | 411 | 0 | 3 | 1 | 7 | 0.0 / -9.86 | 情報保持を優先するため、冒頭の一般論や末尾の案内が残存 |
| **yomiyasu** | [out_yomiyasu_b.md](./outputs/out_yomiyasu_b.md) | 438 | 0 | 1 | 2 | 4 | 0.0 / -8.28 | 表現は整うが、大きな転換点・両論併記・今後の期待という骨格は維持 |

---

## 実測で見えた使い分け

1. 無駄削りと保真の両立（技術記事・解説・記事全般）: `kusami-nuki` が最もバランス良好でした。標準ライブラリだけで動く点も扱いやすいです。
2. note や個人ブログの「人が書いた感」最優先: `stop-ai-slop-jp` が頭一つ抜けて自然でした。ただし原文にない意見まで補いやすいので、社外向け文書や議事録には向きません。
3. 1文字のニュアンス違いも許されない業務文書・仕様書: `yomiyasu`（チェックとハッシュ照合まで完結）か `natural-japanese`（提案・稟議の論理点検に強い）が安心です。逆にエッセイの骨格ごと削りたい用途では慎重すぎて物足りなく映ります。
4. AIっぽい文を機械的に見つけたいとき: `akapen` のローカル ONNX 診断（文ごとの寄与度表示）は非常に強力です。一方、80点超えを狙って強引に書き直すと古風な漢字表記や不自然な単語反復に寄る場合があるため、「診断機」として使うのが安全でした。

詳細な各ツールの挙動や Windows（PowerShell 5.1）環境での注意点（UTF-8 BOM や作業ディレクトリ制約など）は [README.md](./README.md) にまとめています。
