# Henry Mandarin Voice Starter Kit

Build your first Mandarin voiceover or customer support demo with ElevenLabs. Preview text locally with Python or Node.js. No packages to install.

**Prefer a visual workflow?** [Import the n8n article and RSS workflow](https://github.com/HenryAILabHQ/n8n-mandarin-article-to-audio) to preview a Chinese lesson or newsletter without an API key. Recording an MP3 uses ElevenLabs credits.

**[Hear Henry in the Voice Library](https://elevenlabs.io/voices/G7hYRdg2L7YRMnIuBwxY)** · [Import Mandarin Customer Support](https://elevenlabs.io/app/agents/templates/tmpl_9801masg894qf02s5cwc346yf89b) · [Import Mandarin Appliance Advisor](https://elevenlabs.io/app/agents/templates/tmpl_6801mas0xa1neyqawfqbdy8e2c32)

## Try it offline

From the project directory, choose Python 3.10+ or Node.js 22+. Both commands preview the parts and character count locally. The count is for planning and may differ from billed usage.

```sh
python3 henry.py examples/intro.txt --limit 25
node henry.mjs examples/intro.txt --limit 25
```

```text
[1] 为什么一台冰箱标着五百升，却不一定适合你家？
[2] 选购之前，先量一量厨房的预留尺寸，
[3] 再看看冰箱门能不能完全打开。
```

Replace the file with a UTF-8 script. The default limit is 800 Unicode code points per request. The splitter prefers sentence endings, then clauses, then a hard cut. Check boundaries around names, numbers and mixed-language terms. The scripts trim boundary whitespace.

## Generate MP3 files

1. Open the voice link above and add Henry to your ElevenLabs account if required. Check access to Eleven v4 and your available credits.
2. Set `ELEVENLABS_API_KEY` in your local environment using a secret manager or a hidden prompt. Keep keys off the web page and out of source control. In Bash, run `read -rs -p 'ElevenLabs API key ' ELEVENLABS_API_KEY` and then `export ELEVENLABS_API_KEY`.
3. Run **one** of the commands below. Each part sends your script to ElevenLabs and can use credits. Use a new destination directory each time.

```sh
python3 henry.py examples/intro.txt --generate --out python-demo
# Or
node henry.mjs examples/intro.txt --generate --out node-demo
```

Files are numbered from `0001.mp3`. Each part is synthesized independently. On failure the script stops without retrying. Check usage and completed files before resubmitting just the remaining text. For 401 or 403 check key permissions, for 404 verify voice access, and for 429 check account limits. See the [speech API](https://elevenlabs.io/docs/api-reference/text-to-speech/convert).

## Mandarin pronunciation

Use these written-out forms when a number has a specific meaning. You control the script. The CLI leaves these choices to you. Try [readings.txt](examples/readings.txt).

| Display | Spoken Mandarin | Use |
| --- | --- | --- |
| 2026-12-26 | 二零二六年十二月二十六日 | Date |
| 15:30 | 下午三点半 | Appointment |
| ¥1,280.50 | 一千二百八十元五角 | RMB amount |
| 0072 | 零零七二 | Suffix with leading zeros |
| 0.8 kWh | 零点八千瓦时 | Energy |

## Build a support demo

Open the [customer support template](https://elevenlabs.io/app/agents/templates/tmpl_9801masg894qf02s5cwc346yf89b) and choose **Create Agent** in your own workspace. Try “物流三天都没更新了，今天一定能送到吗？” Henry should avoid promising a delivery date and explain where to check. For retail product selection, start with the [appliance template](https://elevenlabs.io/app/agents/templates/tmpl_6801mas0xa1neyqawfqbdy8e2c32).

- [Support configuration](agent/support.json) is a portable reference for the prompt, greeting, V4 Turbo voice and suggested limits. Use the hosted template for native import.
- [Eight acceptance scenarios](agent/scenarios.json) cover delays, returns, double charges, privacy, handoff, instruction conflicts, hazards and sign-off. Run them with fictional inputs only. Calls and hosted evaluations can use credits.
- Review voice, access controls, recording, retention and spending limits after import. The demo has no merchant backend, real transfers or refund permissions. Add verified policies and approved integrations before serving real users.

## 中文快速上手

点击上方链接可试听 Henry，或将普通话客服、家电顾问模板导入自己的工作区。只想做中文配音时，先用上面的预览命令检查分段。把文稿保存为 UTF-8，年份和编号逐位写，金额按元角分写。配置自己的密钥后，带上 `--generate` 才会请求配音。两种语言的命令任选一种即可，避免重复扣费。导入客服模板后请先核对鉴权、录音、保留期限和通话额度。

## Offline checks

```sh
python3 -B -m unittest discover -s tests
node --test tests/henry.test.mjs
```

Tests use simulated responses. They do not measure pronunciation or verify your account's model access.

Henry AI Lab maintains this independent project and may receive royalties from eligible use of Henry. The MIT license covers the code and examples here. The voice, models and hosted services remain subject to their own terms.
