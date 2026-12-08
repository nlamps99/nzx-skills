#!/usr/bin/env python3
"""转述模式（聊天窗口）：用户隔着 Work 主代理，和一个空杯直接聊。

主代理只做三件事：把用户的话原样转过去，把空杯要的材料原样补过去，把空杯的回复原样贴给用户。
空杯每次都是零历史的新进程，所以每一轮都把开场材料和到目前为止的全部对话一起重发；记录存在窗口目录的 chat.json。

用法：
  relay_chat.py open DIR --cup codexchat|claudechat|agychat [--model M] [--effort E] --brief FILE [--deny FILE]
  relay_chat.py say  DIR [--file FILE]          用户这一句，原样转（不给 --file 就从标准输入读）
  relay_chat.py give DIR [FILE ...] [--note 说明] 补空杯要的材料并让它接着答（不给 FILE 就从标准输入读一份）
  relay_chat.py show DIR                         打印聊天记录

say、give 成功时：标准输出只有空杯这一轮的回复原文；它在回复里写了【要材料】的，另在标准错误逐行列出。
发出去之前会扫一遍新加的内容（开场材料、用户的话、材料）：像 IP、私钥、令牌、邮箱、手机号的，或命中 --deny 文件
里正则的，不发、退出码 3，主代理遮掉后再发；确认是误报（比如版本号像 IP）时加 --force。
"""
import argparse
import json
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

CUPS = ('codexchat', 'claudechat', 'agychat')
# agy 单条消息约 19 万字节会被截断而且照样返回成功，留出余量
AGY_LIMIT = 170_000
MATERIAL_MARK = '【要材料】'
DEFAULT_DENY = (
    (r'\b(?:\d{1,3}\.){3}\d{1,3}\b', '像 IP 地址'),
    (r'-----BEGIN [A-Z ]*PRIVATE KEY-----', '私钥'),
    (r'\b(?:sk-[A-Za-z0-9_-]{16,}|ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|xox[abp]-[A-Za-z0-9-]{10,}'
     r'|AKIA[0-9A-Z]{16})', '像令牌或密钥'),
    (r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}', '邮箱'),
    (r'(?<!\d)1[3-9]\d{9}(?!\d)', '像手机号'),
)
FRAME = (
    '你在和一位用户直接对话。中间有一个只负责转话的主代理：它把用户的话原样转给你，把你的回复原样给用户看；'
    '你要的材料它会去取来原样补给你。它不替你们任何一方说话，也不改你们的话。\n'
    '你每次都是一个新进程、记不得以前，所以下面附上了开场材料和到目前为止的全部对话。'
)
NOW = (
    '请接着上面的对话往下说：回答最后那条用户的话；最后一条是补给你的材料时，拿着材料接着答刚才那个问题。'
    '只依据开场材料、补来的材料和对话里的内容；没有依据的不要猜，要猜就标明"推测"。'
    f'需要更多材料才能答准时，在回复最后单独起一行写：{MATERIAL_MARK}要什么（哪个文件或函数、哪段数据、哪段原文），可以写几行。'
)


def _load(directory: Path) -> dict:
    path = directory / 'chat.json'
    if not path.exists():
        sys.exit(f'{path} 不存在：先用 open 开一个窗口')
    return json.loads(path.read_text(encoding='utf-8'))


def _save(directory: Path, chat: dict) -> None:
    (directory / 'chat.json').write_text(json.dumps(chat, ensure_ascii=False, indent=1), encoding='utf-8')


def _read(file: str) -> str:
    return Path(file).read_text(encoding='utf-8') if file else sys.stdin.read()


def _check(chat: dict, text: str, force: bool) -> None:
    """发出去之前扫一遍新加的内容；命中就不发（退出码 3），把命中的地方列出来。"""
    if force:
        return
    rules = list(DEFAULT_DENY) + [(pattern, '自定义规则') for pattern in chat.get('deny') or []]
    hits = []
    for pattern, label in rules:
        for match in re.finditer(pattern, text):
            hits.append(f'{label}：{match.group(0)[:40]}')
    if hits:
        print('没有发出：新加的内容里有不该发给外部模型的东西，遮掉后再发（确认是误报加 --force）：', file=sys.stderr)
        for hit in dict.fromkeys(hits):
            print(f'  - {hit}', file=sys.stderr)
        sys.exit(3)


def _render(chat: dict) -> str:
    parts = [FRAME, '\n# 开场材料\n', chat['brief'].rstrip(), '\n\n# 对话记录（按先后）\n']
    for turn in chat['turns']:
        if turn['role'] == 'user':
            parts.append(f"\n## 用户\n{turn['text'].rstrip()}\n")
        elif turn['role'] == 'cup':
            parts.append(f"\n## 你\n{turn['text'].rstrip()}\n")
        else:
            note = f"：{turn['note']}" if turn.get('note') else ''
            parts.append(f'\n## 主代理按你的要求补的材料{note}\n')
            for item in turn['files']:
                parts.append(f"\n### {item['label']}\n\n```\n{item['text'].rstrip()}\n```\n")
    parts.append(f'\n# 现在\n{NOW}\n')
    return ''.join(parts)


def _call(chat: dict, prompt: str, directory: Path) -> str:
    cup, model, effort = chat['cup'], chat.get('model'), chat.get('effort')
    log = directory / f"{cup}.log"
    if cup == 'codexchat':
        with tempfile.NamedTemporaryFile('r', suffix='.md', dir=directory, delete=False) as out:
            out_path = out.name
        args = ['codexchat', 'exec']
        if model:
            args += ['-m', model]
        if effort:
            args += ['-c', f'model_reasoning_effort="{effort}"']
        args += ['--ephemeral', '-o', out_path, '-']
        with log.open('a', encoding='utf-8') as handle:
            done = subprocess.run(args, input=prompt, text=True, stdout=handle, stderr=subprocess.STDOUT)
        reply = Path(out_path).read_text(encoding='utf-8') if Path(out_path).exists() else ''
        Path(out_path).unlink(missing_ok=True)
    elif cup == 'claudechat':
        args = ['claudechat'] + (['--model', model] if model else []) + (['--effort', effort] if effort else [])
        with log.open('a', encoding='utf-8') as handle:
            done = subprocess.run(args, input=prompt, text=True, stdout=subprocess.PIPE, stderr=handle)
        reply = done.stdout
    else:
        if len(prompt.encode('utf-8')) > AGY_LIMIT:
            sys.exit(f'这一轮要发 {len(prompt.encode("utf-8"))} 字节，超过 agychat 单条消息上限（约 19 万字节会被静默截断）：'
                     '换 codexchat 或 claudechat 开窗，或开一个新窗口')
        args = ['agychat'] + (['--model', model] if model else []) + ['--disable-slash-commands', '-p', prompt]
        with log.open('a', encoding='utf-8') as handle:
            done = subprocess.run(args, text=True, stdout=subprocess.PIPE, stderr=handle)
        reply = done.stdout
    if done.returncode != 0 or not reply.strip():
        sys.exit(f'{cup} 没有正常返回（退出码 {done.returncode}），详情看 {log}；这一轮没有记进聊天记录')
    return reply


def _round(directory: Path, chat: dict, turn: dict) -> None:
    """记下这一条，调空杯，记下回复，把回复原文打到标准输出。空杯失败时这一条也不记，可以原样重发。"""
    trial = {**chat, 'turns': chat['turns'] + [turn]}
    started = time.time()
    reply = _call(trial, _render(trial), directory)
    trial['turns'].append({'role': 'cup', 'text': reply, 'at': time.strftime('%Y-%m-%d %H:%M:%S'),
                           'seconds': round(time.time() - started)})
    _save(directory, trial)
    sys.stdout.write(reply if reply.endswith('\n') else reply + '\n')
    asks = [line.strip() for line in reply.splitlines() if line.strip().startswith(MATERIAL_MARK)]
    for line in asks:
        print(f'空杯要材料：{line}', file=sys.stderr)


def cmd_open(args) -> None:
    directory = Path(args.dir)
    directory.mkdir(parents=True, exist_ok=True)
    if (directory / 'chat.json').exists():
        sys.exit(f'{directory} 里已经有一个窗口；换个目录，或接着用 say')
    deny = [line.strip() for line in Path(args.deny).read_text(encoding='utf-8').splitlines()
            if line.strip() and not line.startswith('#')] if args.deny else []
    chat = {'cup': args.cup, 'model': args.model, 'effort': args.effort, 'deny': deny,
            'brief': Path(args.brief).read_text(encoding='utf-8'), 'turns': [],
            'opened': time.strftime('%Y-%m-%d %H:%M:%S')}
    _check(chat, chat['brief'], args.force)
    _save(directory, chat)
    print(f'窗口已开：{directory}（{args.cup}）')


def cmd_say(args) -> None:
    directory = Path(args.dir)
    chat = _load(directory)
    text = _read(args.file)
    if not text.strip():
        sys.exit('用户这一句是空的')
    _check(chat, text, args.force)
    _round(directory, chat, {'role': 'user', 'text': text, 'at': time.strftime('%Y-%m-%d %H:%M:%S')})


def _shown_name(name: str) -> str:
    """材料文件在空杯那边显示的名字：当前目录（一般是仓库根）里的用相对路径，别处的只用文件名——本机的绝对路径里有用户名、
    临时目录这类不该发出去的东西。"""
    path = Path(name).resolve()
    try:
        return str(path.relative_to(Path.cwd().resolve()))
    except ValueError:
        return path.name


def cmd_give(args) -> None:
    directory = Path(args.dir)
    chat = _load(directory)
    files = ([{'label': f'文件：{_shown_name(name)}', 'text': Path(name).read_text(encoding='utf-8')} for name in args.files]
             if args.files else [{'label': args.note or '材料', 'text': sys.stdin.read()}])
    _check(chat, '\n'.join(item['label'] + '\n' + item['text'] for item in files) + '\n' + (args.note or ''), args.force)
    _round(directory, chat, {'role': 'material', 'note': args.note or '', 'files': files,
                             'at': time.strftime('%Y-%m-%d %H:%M:%S')})


def cmd_show(args) -> None:
    chat = _load(Path(args.dir))
    print(f"空杯：{chat['cup']}  模型：{chat.get('model') or '默认'}  推理档：{chat.get('effort') or '默认'}")
    for turn in chat['turns']:
        if turn['role'] == 'material':
            names = '、'.join(item['label'] for item in turn['files'])
            print(f"\n[补材料 {turn['at']}] {turn.get('note') or ''} {names}")
        else:
            who = '用户' if turn['role'] == 'user' else chat['cup']
            print(f"\n[{who} {turn['at']}]\n{turn['text'].rstrip()}")


def main() -> None:
    parser = argparse.ArgumentParser(description='转述模式：用户隔着主代理和一个空杯直接聊')
    sub = parser.add_subparsers(dest='command', required=True)
    opener = sub.add_parser('open', help='开一个聊天窗口')
    opener.add_argument('dir')
    opener.add_argument('--cup', choices=CUPS, required=True)
    opener.add_argument('--model', default='')
    opener.add_argument('--effort', default='', help='codexchat、claudechat 的推理档；agychat 的档位写在模型 id 里')
    opener.add_argument('--brief', required=True, help='开场材料：背景、要讨论的原文材料、要它扮演的角色；不写主代理的结论')
    opener.add_argument('--deny', default='', help='另加的不许发出去的正则，一行一条（服务器域名、项目里的账号格式等）')
    opener.add_argument('--force', action='store_true')
    opener.set_defaults(func=cmd_open)
    say = sub.add_parser('say', help='转用户这一句')
    say.add_argument('dir')
    say.add_argument('--file', default='')
    say.add_argument('--force', action='store_true')
    say.set_defaults(func=cmd_say)
    give = sub.add_parser('give', help='补空杯要的材料，让它接着答')
    give.add_argument('dir')
    give.add_argument('files', nargs='*')
    give.add_argument('--note', default='')
    give.add_argument('--force', action='store_true')
    give.set_defaults(func=cmd_give)
    show = sub.add_parser('show', help='打印聊天记录')
    show.add_argument('dir')
    show.set_defaults(func=cmd_show)
    args = parser.parse_args()
    args.func(args)


if __name__ == '__main__':
    main()
