#!/usr/bin/env python3
"""Setup & verify isolated zero-tool pure-chat CLIs (agychat + codexchat + claudechat).

Creates isolated pure-chat wrappers without modifying your daily ~/.codex config:
  - ~/.gemini/config/agents/chat/agent.md + ~/.local/bin/agychat
  - ~/.codex-chat/{config.toml,prompt.md,model-catalog.json} + ~/.local/bin/codexchat
  - ~/.claude-chat/prompt.md + ~/.local/bin/claudechat (Claude Code print mode, uses your Claude login)

Usage:
  python3 setup_pure_chat.py --dry-run
  python3 setup_pure_chat.py --install
  python3 setup_pure_chat.py --verify
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import stat
import subprocess
import sys
import tomllib
from pathlib import Path

PURE_PROMPT = (
    "你是一个专注深度思考、逻辑推敲和文字打磨的对话伙伴。"
    "直接、平实地讨论问题，不要套用软件工程汇报模板。\n"
)

AGY_AGENT_MD = f"""---
name: chat
description: 纯净对话与深度思考模式（无文件/终端工具与工程模板干扰）
tools: []
mainAgent: true
subagent: false
commandExecutionPolicy: off
mcpServers: []
skills: []
inheritCustomizations: false
excludeDefaultComponents: true
---
{PURE_PROMPT}"""

def agychat_sh(model: str | None) -> str:
    model_flag = f" --model {model}" if model else ""
    return f"""#!/usr/bin/env sh
mkdir -p "$HOME/.agy-empty"
cd "$HOME/.agy-empty" || exit 1
exec agy --agent chat{model_flag} "$@"
"""


def claudechat_sh(model: str, effort: str) -> str:
    # --bare 会跳过钥匙串，订阅登录读不到，所以不用；--setting-sources "" 不加载 user/project/local 设置（钩子、插件、权限）
    # CLAUDECHAT_FORCE_MODEL 放在 "$@" 之后，盖过固定模型和调用方传的 --model（claude 取最后一个）。
    # Panecast 分享窗口设它为 opus；它出现之前开的分享窗口在 ~/Panecast-Shares 里，同样按 opus。
    return f"""#!/usr/bin/env sh
force=${{CLAUDECHAT_FORCE_MODEL:-}}
case "$PWD/" in "$HOME/Panecast-Shares/"*) force=${{force:-opus}} ;; esac
mkdir -p "$HOME/.claude-empty"
cd "$HOME/.claude-empty" || exit 1
exec claude -p --tools "" --system-prompt "$(cat "$HOME/.claude-chat/prompt.md")" \\
  --disable-slash-commands --strict-mcp-config --setting-sources "" \\
  --no-session-persistence --model {model} --effort {effort} "$@" ${{force:+--model "$force"}}
"""

CODEXCHAT_SH = """#!/usr/bin/env sh
clean_path=$(printf "%s" "$PATH" | tr ':' '\\n' | grep -v 'cmux-cli-shims' | paste -sd ':' -)
export PATH="$clean_path"
export CODEX_HOME="$HOME/.codex-chat"
mkdir -p "$HOME/.codex-empty"
cd "$HOME/.codex-empty" || exit 1
if [ "${1:-}" = "exec" ] || [ "${1:-}" = "e" ]; then
  shift
  exec codex exec --skip-git-repo-check "$@"
else
  exec codex --no-daemon "$@"
fi
"""


def _toml_val(val: object) -> str:
    if isinstance(val, bool):
        return "true" if val else "false"
    if isinstance(val, (int, float)):
        return str(val)
    if isinstance(val, str):
        return json.dumps(val, ensure_ascii=False)
    if isinstance(val, list):
        return "[" + ", ".join(_toml_val(x) for x in val) + "]"
    raise TypeError(f"Unsupported TOML scalar/list value: {type(val)}")


def build_tool_free_catalog(home: Path) -> Path | None:
    """Write ~/.codex-chat/model-catalog.json: the current model catalog with tools stripped.

    Newer codex (seen on 0.170) ships models with `tool_mode = code_mode_only`, which adds a
    JavaScript exec/wait toolset plus experimental tools even when every tool feature is off.
    Clearing `tool_mode`, `experimental_supported_tools` and `apply_patch_tool_type` removes them.
    Returns None (and keeps the old behaviour) when this codex has no `debug models`.
    """
    proc = subprocess.run(["codex", "debug", "models"], capture_output=True, text=True, timeout=120)
    if proc.returncode != 0:
        print("[warn] 'codex debug models' failed; codexchat keeps the default model catalog (tool schemas may remain).")
        return None
    catalog = json.loads(proc.stdout)
    for model in catalog.get("models", []):
        model["tool_mode"] = None
        model["experimental_supported_tools"] = []
        model["apply_patch_tool_type"] = None
    out = home / ".codex-chat" / "model-catalog.json"
    out.write_text(json.dumps(catalog, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[ok] Wrote {out} ({len(catalog.get('models', []))} models, tools stripped)")
    return out


def build_codex_chat_toml(
    home: Path, effort: str = "high", catalog_path: Path | None = None, model: str | None = None
) -> str:
    src_cfg = home / ".codex" / "config.toml"
    parsed: dict = {}
    if src_cfg.exists():
        parsed = tomllib.loads(src_cfg.read_text(encoding="utf-8"))

    lines: list[str] = []
    for key in ("model", "model_catalog_json", "model_provider"):
        if key == "model_catalog_json" and catalog_path is not None:
            lines.append(f"{key} = {_toml_val(str(catalog_path))}")
        elif key == "model" and model:
            lines.append(f"{key} = {_toml_val(model)}")
        elif key in parsed:
            lines.append(f"{key} = {_toml_val(parsed[key])}")

    prompt_path = home / ".codex-chat" / "prompt.md"
    lines.extend(
        [
            f"model_reasoning_effort = {_toml_val(effort)}",
            'model_verbosity = "high"',
            f"model_instructions_file = {_toml_val(str(prompt_path))}",
            'approval_policy = "never"',
            'sandbox_mode = "read-only"',
            "project_doc_max_bytes = 0",
            "suppress_unstable_features_warning = true",
            'web_search = "disabled"',
            # 不注入权限/沙箱说明、协作模式说明和 <environment_context>（cwd、shell、日期）
            "include_permissions_instructions = false",
            "include_collaboration_mode_instructions = false",
            "include_environment_context = false",
            "",
            "[agents]",
            "enabled = false",
            "",
            # 不往提示里列 ~/.agents/skills 等目录下的技能，也不加载自带的系统技能
            "[skills]",
            "include_instructions = false",
            "",
            "[skills.bundled]",
            "enabled = false",
            "",
            # 去掉 request_user_input 工具
            "[tools.experimental_request_user_input]",
            "enabled = false",
        ]
    )

    providers = parsed.get("model_providers")
    if isinstance(providers, dict):
        selected = parsed.get("model_provider")
        names = [selected] if isinstance(selected, str) and selected in providers else list(providers.keys())
        for name in names:
            table = providers.get(name)
            if not isinstance(table, dict):
                continue
            lines.append("")
            lines.append(f"[model_providers.{name}]")
            for k, v in table.items():
                if isinstance(v, (bool, int, float, str, list)):
                    lines.append(f"{k} = {_toml_val(v)}")

    lines.extend(
        [
            "",
            "[features]",
            "daemon_auto_start = false",
            "plugins = false",
            "apps = false",
            "shell_tool = false",
            "unified_exec = false",
            "computer_use = false",
            "browser_use = false",
            "browser_use_external = false",
            "multi_agent_v2 = false",
            "image_generation = false",
            "view_image = false",
            "sleep_tool = false",
            "goals = false",
            "hooks = false",
            "code_mode_host = false",
            "skip_host_skill_discovery = true",
            "omit_skill_descriptions = true",
            "",
        ]
    )
    return "\n".join(lines)


def _write_exec(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    path.chmod(path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)


def _ensure_symlink(src: Path, dst: Path) -> None:
    if not src.exists():
        return
    if dst.is_symlink() or dst.exists():
        if dst.is_symlink() and dst.resolve() == src.resolve():
            return
        dst.unlink()
    dst.symlink_to(src)


def install(
    home: Path,
    effort: str,
    force: bool,
    codex_model: str | None = None,
    agy_model: str | None = None,
    claude_model: str = "fable",
    claude_effort: str = "high",
) -> None:
    bin_dir = home / ".local" / "bin"
    has_agy = shutil.which("agy") is not None
    has_codex = shutil.which("codex") is not None

    if has_agy:
        agent_md = home / ".gemini" / "config" / "agents" / "chat" / "agent.md"
        agychat_bin = bin_dir / "agychat"
        if force or not agent_md.exists():
            agent_md.parent.mkdir(parents=True, exist_ok=True)
            agent_md.write_text(AGY_AGENT_MD, encoding="utf-8")
            print(f"[ok] Wrote {agent_md}")
        else:
            print(f"[skip] Exists: {agent_md} (pass --force to overwrite)")

        if force or not agychat_bin.exists():
            _write_exec(agychat_bin, agychat_sh(agy_model))
            print(f"[ok] Wrote executable {agychat_bin}")
        else:
            print(f"[skip] Exists: {agychat_bin} (pass --force to overwrite)")
    else:
        print("[info] 'agy' not found in PATH; skipped agychat setup.")

    if has_codex:
        chat_home = home / ".codex-chat"
        chat_home.mkdir(parents=True, exist_ok=True)
        src_codex = home / ".codex"
        for item in ("auth.json", ".cockpit_codex_auth.json", "model-catalogs"):
            _ensure_symlink(src_codex / item, chat_home / item)

        prompt_md = chat_home / "prompt.md"
        cfg_toml = chat_home / "config.toml"
        codexchat_bin = bin_dir / "codexchat"

        if force or not prompt_md.exists():
            prompt_md.write_text(PURE_PROMPT, encoding="utf-8")
            print(f"[ok] Wrote {prompt_md}")
        if force or not cfg_toml.exists():
            catalog_path = build_tool_free_catalog(home)
            cfg_toml.write_text(
                build_codex_chat_toml(home, effort=effort, catalog_path=catalog_path, model=codex_model),
                encoding="utf-8",
            )
            cfg_toml.chmod(0o600)
            print(f"[ok] Wrote {cfg_toml} (mode 0600)")
        else:
            print(f"[skip] Exists: {cfg_toml} (pass --force to overwrite)")

        if force or not codexchat_bin.exists():
            _write_exec(codexchat_bin, CODEXCHAT_SH)
            print(f"[ok] Wrote executable {codexchat_bin}")
        else:
            print(f"[skip] Exists: {codexchat_bin} (pass --force to overwrite)")
    else:
        print("[info] 'codex' not found in PATH; skipped codexchat setup.")

    if shutil.which("claude") is not None:
        claude_home = home / ".claude-chat"
        claude_home.mkdir(parents=True, exist_ok=True)
        prompt_md = claude_home / "prompt.md"
        claudechat_bin = bin_dir / "claudechat"
        if force or not prompt_md.exists():
            prompt_md.write_text(PURE_PROMPT, encoding="utf-8")
            print(f"[ok] Wrote {prompt_md}")
        if force or not claudechat_bin.exists():
            _write_exec(claudechat_bin, claudechat_sh(claude_model, claude_effort))
            print(f"[ok] Wrote executable {claudechat_bin} (model {claude_model}, effort {claude_effort})")
        else:
            print(f"[skip] Exists: {claudechat_bin} (pass --force to overwrite)")
    else:
        print("[info] 'claude' not found in PATH; skipped claudechat setup.")


def _probe_codex_tokens(cmd: list[str], cwd: Path) -> int | None:
    proc = subprocess.run(
        cmd,
        input="回复两个字：正常\n",
        text=True,
        cwd=str(cwd),
        capture_output=True,
        timeout=90,
    )
    for line in proc.stdout.splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            evt = json.loads(line)
        except json.JSONDecodeError:
            continue
        if evt.get("type") == "turn.completed" and isinstance(evt.get("usage"), dict):
            return evt["usage"].get("input_tokens")
    return None


def _probe_agy_tokens(cmd: list[str], cwd: Path) -> int | None:
    proc = subprocess.run(cmd, text=True, cwd=str(cwd), capture_output=True, timeout=180)
    try:
        usage = json.loads(proc.stdout).get("usage") or {}
    except json.JSONDecodeError:
        return None
    return usage.get("input_tokens")


def _probe_claude_tokens(cmd: list[str], cwd: Path) -> int | None:
    proc = subprocess.run(cmd, input="回复两个字：正常", text=True, cwd=str(cwd), capture_output=True, timeout=300)
    try:
        usage = json.loads(proc.stdout).get("usage") or {}
    except json.JSONDecodeError:
        return None
    keys = ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens")
    return sum(int(usage.get(k) or 0) for k in keys) or None


def verify(home: Path) -> None:
    codex_bin = shutil.which("codex")
    agy_bin = shutil.which("agy")
    codexchat_bin = home / ".local" / "bin" / "codexchat"
    agychat_bin = home / ".local" / "bin" / "agychat"

    if agy_bin and agychat_bin.exists():
        print("[bench] agy probe ('回复两个字：正常')...")
        # 不传 --effort：agychat 若用 --agy-model 固定了模型，再传 --effort 会被 agy 判为冲突（档位写在模型 id 里）
        probe = ["--disable-slash-commands", "--output-format", "json", "-p", "回复两个字：正常"]
        agy_tok = _probe_agy_tokens([agy_bin, *probe], cwd=Path("/tmp"))
        agychat_tok = _probe_agy_tokens([str(agychat_bin), *probe], cwd=Path("/tmp"))
        print("\n| 运行方式 | 单轮 input_tokens |")
        print("| --- | --- |")
        print(f"| /tmp 空目录默认 agy | {agy_tok if agy_tok is not None else 'N/A'} |")
        print(f"| 空杯纯聊 agychat | {agychat_tok if agychat_tok is not None else 'N/A'} |\n")
    elif agychat_bin.exists():
        print(f"[check] agychat present at {agychat_bin} (agy not in PATH; skipped probe)")
    claudechat_bin = home / ".local" / "bin" / "claudechat"
    if claudechat_bin.exists():
        print("[bench] claudechat probe ('回复两个字：正常')...")
        claude_tok = _probe_claude_tokens([str(claudechat_bin), "--output-format", "json"], cwd=Path("/tmp"))
        print(f"| 空杯纯聊 claudechat | {claude_tok if claude_tok is not None else 'N/A'} |\n")
    if not codex_bin or not codexchat_bin.exists():
        print("[info] codex or ~/.local/bin/codexchat missing; skipping input_tokens benchmark.")
        return

    print("[bench] Running fixed low-effort probe ('回复两个字：正常')...")
    cwd = Path.cwd()
    repo_tok = _probe_codex_tokens(
        [codex_bin, "exec", "--ephemeral", "--skip-git-repo-check", "-c", 'model_reasoning_effort="low"', "--json", "-"],
        cwd=cwd,
    )
    tmp_tok = _probe_codex_tokens(
        [codex_bin, "exec", "--ephemeral", "--skip-git-repo-check", "-c", 'model_reasoning_effort="low"', "--json", "-"],
        cwd=Path("/tmp"),
    )
    clean_tok = _probe_codex_tokens(
        [str(codexchat_bin), "exec", "--ephemeral", "-c", 'model_reasoning_effort="low"', "--json", "-"],
        cwd=Path("/tmp"),
    )

    print("\n| 运行方式 | 单轮 input_tokens |")
    print("| --- | --- |")
    print(f"| 当前目录默认 codex ({cwd.name}) | {repo_tok if repo_tok is not None else 'N/A'} |")
    print(f"| /tmp 空目录默认 codex | {tmp_tok if tmp_tok is not None else 'N/A'} |")
    print(f"| 空杯纯聊 codexchat | {clean_tok if clean_tok is not None else 'N/A'} |")
    if repo_tok and clean_tok:
        saved = repo_tok - clean_tok
        pct = saved / repo_tok * 100
        print(f"\n[ok] Stripped {saved:,} background input tokens (-{pct:.1f}%).")


def main() -> int:
    parser = argparse.ArgumentParser(description="Install or verify agychat + codexchat pure-chat wrappers.")
    parser.add_argument("--dry-run", action="store_true", help="Preview targets without writing files or leaking secrets.")
    parser.add_argument("--install", action="store_true", help="Create pure-chat configs and wrapper binaries.")
    parser.add_argument("--force", action="store_true", help="Overwrite existing wrapper files during --install.")
    parser.add_argument("--verify", action="store_true", help="Run single-turn input_tokens benchmark.")
    parser.add_argument("--effort", default="high", choices=["low", "medium", "high", "xhigh", "max"], help="Default reasoning effort for codexchat.")
    parser.add_argument("--codex-model", default=None, help="Model for codexchat (default: inherit `model` from ~/.codex/config.toml).")
    parser.add_argument("--agy-model", default=None, help="Model id for agychat, e.g. gemini-4-carbon-high (default: agy's own setting; see `agy models`).")
    parser.add_argument("--claude-model", default="fable", help="Model for claudechat: an alias (fable/opus/sonnet) or a full name.")
    parser.add_argument("--claude-effort", default="high", choices=["low", "medium", "high", "xhigh", "max"], help="Reasoning effort for claudechat.")
    args = parser.parse_args()

    if not (args.dry_run or args.install or args.verify):
        parser.print_help()
        return 0

    home = Path.home()
    if args.dry_run:
        print("Targets:")
        print(f"  - {home / '.gemini/config/agents/chat/agent.md'}")
        print(f"  - {home / '.local/bin/agychat'}")
        print(f"  - {home / '.codex-chat/prompt.md'}")
        print(f"  - {home / '.codex-chat/config.toml'} (inherits provider routing from ~/.codex/config.toml)")
        print(f"  - {home / '.codex-chat/model-catalog.json'} (current model catalog with tool schemas stripped)")
        print(f"  - {home / '.local/bin/codexchat'}")
        print(f"  - {home / '.claude-chat/prompt.md'}")
        print(f"  - {home / '.local/bin/claudechat'} (claude -p, no tools/settings/MCP, model {args.claude_model}, effort {args.claude_effort})")

    if args.install:
        install(
            home,
            effort=args.effort,
            force=args.force,
            codex_model=args.codex_model,
            agy_model=args.agy_model,
            claude_model=args.claude_model,
            claude_effort=args.claude_effort,
        )
    if args.verify:
        verify(home)
    return 0


if __name__ == "__main__":
    sys.exit(main())
