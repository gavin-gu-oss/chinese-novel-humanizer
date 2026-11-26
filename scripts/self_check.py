#!/usr/bin/env python3
"""中文小说去 AI 味与活人感硬指标自检脚本（零第三方依赖）。

用法:
    python3 scripts/self_check.py <章节文件路径>
"""

import math
import re
import sys
from pathlib import Path

QUOTE_PATTERN = re.compile(r"“[^”]*”|「[^」]*」|\"[^\"]*\"")
CJK_PATTERN = re.compile(r"[\u4e00-\u9fff]")

SILENCE_WORDS = [
    "沉默了",
    "没说话",
    "看了很久",
    "久久没有开口",
    "陷入了沉默",
    "半晌没说话",
]

FINGERPRINTS = {
    "通用/结构病灶": [
        r"不是[^，。！？\n]{1,16}，而是",
        r"不仅仅是[^，。！？\n]{1,16}，更是",
        r"归根结底",
        r"事实上",
        r"在这个[^，。！？\n]{1,12}时代",
        r"进行[了着过]?[\u4e00-\u9fff]{2,4}",
        r"这几个月来，他一直",
        r"他一直以为",
    ],
    "Claude 指纹": [
        r"很[\u4e00-\u9fff]{1,2}，很[\u4e00-\u9fff]{1,2}",
        r"一点一点",
        r"一动不动",
        r"一种说不出的",
    ],
    "ChatGPT 指纹": [
        r"瞳孔骤缩",
        r"嘴角勾起一抹",
        r"眼底闪过一丝",
        r"指节发白",
        r"深吸一口气",
        r"空气仿佛凝固",
        r"与此同时",
        r"换言之",
        r"显而易见",
    ],
    "Gemini 指纹": [
        r"刹那间",
        r"陡然间",
        r"骤然",
        r"赫然",
        r"宛如",
        r"犹如",
        r"轰然",
    ],
}


def strip_dialogue(text: str) -> str:
    """剥离引号内的人物对白，避免误杀角色声口。"""
    return QUOTE_PATTERN.sub("", text)


def split_sentences(text: str) -> list[str]:
    parts = re.split(r"[。！？!?]+", text)
    return [p.strip() for p in parts if len(CJK_PATTERN.findall(p)) > 0]


def analyze(text: str) -> dict:
    total_cjk = len(CJK_PATTERN.findall(text))
    paragraphs = [p.strip() for p in text.splitlines() if p.strip() and not p.strip().startswith("#")]

    narration_paras = []
    single_sentence_paras = 0
    all_narration_sentences = []

    for para in paragraphs:
        narr = strip_dialogue(para).strip()
        if len(CJK_PATTERN.findall(narr)) < 4:
            continue
        narration_paras.append(narr)
        sents = split_sentences(narr)
        if len(sents) <= 1:
            single_sentence_paras += 1
        all_narration_sentences.extend(sents)

    single_ratio = (single_sentence_paras / len(narration_paras) * 100.0) if narration_paras else 0.0

    sent_lens = [len(CJK_PATTERN.findall(s)) for s in all_narration_sentences]
    if len(sent_lens) >= 2:
        mean_len = sum(sent_lens) / len(sent_lens)
        variance = sum((x - mean_len) ** 2 for x in sent_lens) / len(sent_lens)
        std_dev = math.sqrt(variance)
    else:
        mean_len = sent_lens[0] if sent_lens else 0.0
        std_dev = 0.0

    full_narration = "\n".join(narration_paras)
    silence_hits = {w: full_narration.count(w) for w in SILENCE_WORDS if full_narration.count(w) > 0}
    silence_total = sum(silence_hits.values())
    dash_count = full_narration.count("——")

    fp_hits = {}
    for group, patterns in FINGERPRINTS.items():
        group_matches = []
        for pat in patterns:
            found = re.findall(pat, full_narration)
            if found:
                group_matches.append((pat, len(found), found[:3]))
        if group_matches:
            fp_hits[group] = group_matches

    return {
        "total_cjk": total_cjk,
        "narration_para_count": len(narration_paras),
        "single_sentence_paras": single_sentence_paras,
        "single_ratio": single_ratio,
        "sentence_count": len(sent_lens),
        "mean_sent_len": mean_len,
        "std_dev": std_dev,
        "silence_total": silence_total,
        "silence_hits": silence_hits,
        "dash_count": dash_count,
        "fp_hits": fp_hits,
    }


def main() -> int:
    if len(sys.argv) < 2:
        print("用法: python3 scripts/self_check.py <章节文件路径>")
        return 2

    target = Path(sys.argv[1])
    if not target.is_file():
        print(f"错误: 找不到文件 {target}")
        return 2

    text = target.read_text(encoding="utf-8")
    r = analyze(text)

    ok_single = r["single_ratio"] <= 25.0
    ok_std = r["std_dev"] >= 14.0
    ok_silence = r["silence_total"] <= 2
    ok_dash = r["dash_count"] <= 2
    ok_fp = len(r["fp_hits"]) == 0

    print(f"=== 去 AI 味自检报告: {target.name} ===")
    print(f"纯汉字数:       {r['total_cjk']} 字")
    print(f"叙述自然段数:   {r['narration_para_count']} 段")
    print(f"叙述单句段占比: {r['single_ratio']:.1f}% ({r['single_sentence_paras']}/{r['narration_para_count']})  [{'PASS' if ok_single else 'WARN'} 阈值 <= 25%]")
    print(f"叙述句长均值:   {r['mean_sent_len']:.1f} 字")
    print(f"叙述句长标准差: {r['std_dev']:.2f}  [{'PASS' if ok_std else 'WARN'} 阈值 >= 14.0]")
    print(f"静默留白词:     {r['silence_total']} 次  [{'PASS' if ok_silence else 'WARN'} 阈值 <= 2] {r['silence_hits'] or ''}")
    print(f"叙述层破折号:   {r['dash_count']} 处  [{'PASS' if ok_dash else 'WARN'} 阈值 <= 2]")

    if ok_fp:
        print("三模型指纹命中: 0 项  [PASS]")
    else:
        print("三模型指纹命中: [WARN]")
        for group, items in r["fp_hits"].items():
            print(f"  - {group}:")
            for pat, cnt, samples in items:
                print(f"      {pat} -> {cnt} 次 (示例: {', '.join(samples)})")

    all_ok = ok_single and ok_std and ok_silence and ok_dash and ok_fp
    print(f"\n综合结论: {'全部达标 (PASS)' if all_ok else '存在待优化项 (NEEDS POLISH)'}")
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
