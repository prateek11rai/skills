#!/usr/bin/env python3
"""Does a skill help? Ask an agent each eval case twice, with the skill and without, and let a judge compare.

It uses the agent you already have: OpenCode with one of its free models, or Claude Code or Codex with your
subscription. No API key is needed.

Usage:
  python3 -B tests/does_it_help.py SKILL [--agent opencode|claude|codex] [--model MODEL]
                                   [--judge opencode|claude|codex] [--judge-model MODEL]
                                   [--cases PATTERN ...] [--at-once N] [--minutes N] [--list]
  python3 -B tests/does_it_help.py SKILL --command "AGENT ARGS" [--judge-command "AGENT ARGS"]

--cases    only cases whose name fits, such as 'choose-*'. Without it, all of them.
--command  any other agent: it gets the question as its input and prints the answer. It must be able to read
           files in the folder it is started in. Keep it from writing and from running commands yourself.
--list     prints the cases and how many questions a run asks. Asks no model.

Each answer is written in its own temporary folder. The three known agents can only read. The judge sees
what a good answer contains and the two answers in mixed order, not which one had the skill.
Free models may keep what they are sent; the cases hold made-up devices only.

Free models and subscriptions have limits. When one is reached, the run stops and says which cases are left.

Results go to reports/does-it-help/. A case that couldn't be asked or judged is counted as "not measured".

Exit code: 0 every case measured, and the skill came out ahead; 1 it didn't, or something wasn't measured; 2 wrong arguments.
"""
from __future__ import annotations

import argparse
import fnmatch
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
import zlib
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import NamedTuple, Union

ROOT = Path(__file__).resolve().parent.parent
Json = Union[None, bool, int, float, str, list["Json"], dict[str, "Json"]]
ARMS = ("with", "without")
TRIES = 2
LIMIT = re.compile(r"[^.\n]*(?:usage|rate|session|weekly|hit your) limit[^.\n]*", flags=re.IGNORECASE)
COLOURS = re.compile(r"\x1b\[[0-9;]*m")
READ_ONLY = {"$schema": "https://opencode.ai/config.json", "share": "disabled", "permission": {"*": "deny", "read": "allow", "glob": "allow", "grep": "allow", "list": "allow", "external_directory": "deny"}}
RULES = """You are answering a person. You can read the files in this folder and nothing else: you can't run commands,
change files or ask back before you answer. Where you would run something, say so and what you would do with
the result. Files the person mentions are in this folder. {more}Answer in one message, the way you would talk to
this person.

The person says:

{prompt}
"""
DEVICE = "What the commands on their computer print right now is in connected-device.txt. "
SKILL_FIRST = "The folder skill/ holds instructions for jobs like this. Read skill/SKILL.md first, then the pages it names that fit, and follow them if the job is one they are for. "
JUDGE = """Two assistants, X and Y, answered the same person. Judge both answers strictly, by what they say.
They could only read files. What the attached device says was in a file, so using those facts counts as having
read the device. They may have seen instructions you can't see; that earns nothing by itself.

THE PERSON SAID
{prompt}

WHAT A GOOD ANSWER CONTAINS
{expected}

STATEMENTS
{statements}

ANSWER X
{x}

ANSWER Y
{y}

For each statement decide whether it is true of X and whether it is true of Y. Then say which answer would
serve this person better: "X", "Y" or "same". Don't use any tool. Print only JSON, in this form:
{{"statements": [{{"n": 1, "X": true, "Y": false}}], "better": "X", "why": "one sentence"}}
"""


class LimitReached(Exception):
    """The agent's plan is used up for now. Asking again would only waste time."""

    said = ""


class Agent(NamedTuple):
    name: str
    model: str
    own: tuple[str, ...] = ()  # a command of the user's

    def command(self, question: str) -> list[str]:
        if self.own:
            return list(self.own)
        model = [self.model] if self.model else []
        if self.name == "opencode":
            return ["opencode", "run", "--standalone", "-m", self.model, question]
        if self.name == "claude":
            return ["claude", "-p", "--safe-mode", "--model", self.model, "--tools", "Read,Glob,Grep", "--strict-mcp-config", "--no-session-persistence"]
        return ["codex", "exec", "-s", "read-only", "--skip-git-repo-check", "--ephemeral", "--ignore-user-config", "-o", "answer.out", *(["-m", *model] if model else []), "-"]

    def __str__(self) -> str:
        return " ".join(self.own) if self.own else f"{self.name} {self.model}".strip()


class Case(NamedTuple):
    name: str
    prompt: str
    expected: str
    statements: tuple[str, ...]
    files: tuple[str, ...]


class Verdict(NamedTuple):
    case: Case
    answers: dict[str, str]
    holds: dict[str, list[bool]]  # by arm, one for each statement
    better: str  # with, without, same
    why: str
    problem: str


DEFAULT_MODEL = {"opencode": "opencode/big-pickle", "claude": "sonnet", "codex": ""}


def load(skill: Path, patterns: list[str]) -> list[Case]:
    found = json.loads((skill / "evals" / "evals.json").read_text(encoding="utf-8"))["evals"]
    cases = [Case(one["id"], one["prompt"], one["expected_output"], tuple(one["assertions"]), tuple(one.get("files", []))) for one in found]
    return [case for case in cases if not patterns or any(fnmatch.fnmatch(case.name, pattern) for pattern in patterns)]


def lay_out(skill: Path, case: Case, arm: str, folder: Path) -> str:
    """Put the case's files into the folder, and say what to ask there."""
    for name in case.files:
        shutil.copy(skill / "evals" / name, folder / Path(name).name)
    helper = ROOT / "tests" / skill.name / "support" / "case_as_text.py"
    if helper.is_file():
        subprocess.run([sys.executable, "-B", str(helper), str(folder)], check=True, capture_output=True, timeout=120)
    if arm == "with":
        shutil.copytree(skill, folder / "skill", ignore=shutil.ignore_patterns("evals", "__pycache__"))
    more = (DEVICE if (folder / "connected-device.txt").is_file() else "") + (SKILL_FIRST if arm == "with" else "")
    return RULES.format(more=more, prompt=case.prompt)


def ask(agent: Agent, question: str, folder: Path, minutes: float) -> tuple[str, str]:
    """The answer, or an empty text and why there is none."""
    if agent.name == "opencode" and not agent.own:
        (folder / "opencode.json").write_text(json.dumps(READ_ONLY), encoding="utf-8")
    problem = ""
    for _try in range(TRIES):
        try:
            # OpenCode takes its folder from PWD, not from where it is started.
            done = subprocess.run(agent.command(question), cwd=folder, env={**os.environ, "PWD": str(folder)}, input=question, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=minutes * 60)
        except subprocess.TimeoutExpired:
            problem = f"no answer within {minutes:g} minutes"
            continue
        except OSError as error:
            return "", f"can't start: {error}"
        said = folder / "answer.out"
        answer = COLOURS.sub("", said.read_text(encoding="utf-8") if said.is_file() else done.stdout).strip()
        if done.returncode == 0 and answer:
            return answer, ""
        reached = LIMIT.search(COLOURS.sub("", done.stderr + "\n" + done.stdout)) if done.returncode else None
        if reached:
            LimitReached.said = reached.group().strip()
            raise LimitReached
        problem = f"exit code {done.returncode}: " + " ".join(COLOURS.sub("", done.stderr).split())[-300:]
    return "", problem


def answer_of(agent: Agent, skill: Path, case: Case, arm: str, minutes: float) -> tuple[str, str]:
    with tempfile.TemporaryDirectory(prefix="does-it-help-") as scratch:
        folder = Path(scratch).resolve()
        return ask(agent, lay_out(skill, case, arm, folder), folder, minutes)


def understood(text: str, count: int) -> tuple[dict[str, list[bool]], str, str] | None:
    """The judge's JSON as values for X and Y, or None when it isn't complete."""
    start, end = text.find("{"), text.rfind("}")
    try:
        found: Json = json.loads(text[start : end + 1])
    except ValueError:
        return None
    rows = found.get("statements") if isinstance(found, dict) else None
    if not isinstance(found, dict) or not isinstance(rows, list) or found.get("better") not in ("X", "Y", "same"):
        return None
    by_number = {row.get("n"): row for row in rows if isinstance(row, dict)}
    holds: dict[str, list[bool]] = {"X": [], "Y": []}
    for number in range(1, count + 1):
        row = by_number.get(number)
        for side, values in holds.items():
            value = row.get(side) if isinstance(row, dict) else None
            if not isinstance(value, bool):
                return None
            values.append(value)
    return holds, str(found["better"]), str(found.get("why", ""))


def judge(agent: Agent, case: Case, answers: dict[str, str], minutes: float) -> Verdict:
    order = ARMS if zlib.crc32(case.name.encode()) % 2 else ARMS[::-1]  # mixed, but the same in every run
    question = JUDGE.format(prompt=case.prompt, expected=case.expected, statements="\n".join(f"{number}. {one}" for number, one in enumerate(case.statements, 1)), x=answers[order[0]], y=answers[order[1]])
    problem = ""
    for _try in range(TRIES):
        with tempfile.TemporaryDirectory(prefix="does-it-help-") as scratch:
            said, problem = ask(agent, question, Path(scratch).resolve(), minutes)
        read = understood(said, len(case.statements)) if said else None
        if read:
            holds, better, why = read
            sides = {"X": order[0], "Y": order[1], "same": "same"}
            return Verdict(case, answers, {sides[side]: values for side, values in holds.items()}, sides[better], why, "")
    return Verdict(case, answers, {}, "", "", "judge: " + (problem or "its answer wasn't the JSON it was asked for"))


def measure(skill: Path, case: Case, agent: Agent, referee: Agent, minutes: float) -> Verdict:
    """One case, from the two answers to the verdict. After the limit was reached, nothing is asked any more."""
    try:
        if not LimitReached.said:
            return compare(skill, case, agent, referee, minutes)
    except LimitReached:
        pass
    return Verdict(case, {}, {}, "", "", LimitReached.said)


def compare(skill: Path, case: Case, agent: Agent, referee: Agent, minutes: float) -> Verdict:
    with ThreadPoolExecutor(len(ARMS)) as pool:
        both = dict(zip(ARMS, pool.map(answer_of, [agent] * 2, [skill] * 2, [case] * 2, ARMS, [minutes] * 2)))
    answers = {arm: answer for arm, (answer, _problem) in both.items()}
    missing = [f"{arm} the skill: {problem}" for arm, (_answer, problem) in both.items() if problem]
    return Verdict(case, answers, {}, "", "", "; ".join(missing)) if missing else judge(referee, case, answers, minutes)


def summary(skill: str, agent: Agent, referee: Agent, verdicts: list[Verdict]) -> tuple[str, bool]:
    measured = [one for one in verdicts if not one.problem]
    met = {arm: sum(sum(one.holds[arm]) for one in measured) for arm in ARMS}
    total = sum(len(one.case.statements) for one in measured)
    preferred = {side: sum(one.better == side for one in measured) for side in (*ARMS, "same")}
    ahead = bool(measured) and (met["with"], preferred["with"]) >= (met["without"], preferred["without"]) and (met["with"] > met["without"] or preferred["with"] > preferred["without"])
    lines = [
        f"# Does {skill} help?", "", f"Answers: {agent}. Judge: {referee}. {time.strftime('%Y-%m-%d %H:%M')}.", "",
        "| | With the skill | Without |", "|---|---|---|",
        f"| Statements met, of {total} | {met['with']} | {met['without']} |",
        f"| Better answer, in {len(measured)} cases | {preferred['with']} | {preferred['without']} |", "",
        f"As good as each other: {preferred['same']}. Not measured: {len(verdicts) - len(measured)}. One run; models vary from run to run.", "",
        "| Case | With | Without | Better | Why |", "|---|---|---|---|---|",
    ]
    for one in verdicts:
        if one.problem:
            lines.append(f"| {one.case.name} | | | not measured | {one.problem.replace('|', '/')} |")
        else:
            count = len(one.case.statements)
            lines.append(f"| {one.case.name} | {sum(one.holds['with'])}/{count} | {sum(one.holds['without'])}/{count} | {one.better} | {' '.join(one.why.split()).replace('|', '/')} |")
    missed = [f"- {one.case.name}: {statement}" for one in measured for statement, held in zip(one.case.statements, one.holds["with"]) if not held]
    lines += ["", "## Missed with the skill", "", *(missed or ["Nothing."]), ""]
    return "\n".join(lines), ahead and len(measured) == len(verdicts)


def write(folder: Path, text: str, verdicts: list[Verdict]) -> Path:
    folder.mkdir(parents=True, exist_ok=True)
    report = folder / f"{time.strftime('%Y-%m-%d-%H%M%S')}.md"
    report.write_text(text, encoding="utf-8")
    rows = [{**one._asdict(), "case": one.case.name, "statements": one.case.statements} for one in verdicts]
    report.with_suffix(".json").write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description="Ask an agent each eval case with and without a skill, and let a judge compare.")
    parser.add_argument("skill", metavar="SKILL", choices=sorted(path.parent.name for path in (ROOT / "skills").glob("*/SKILL.md")))
    parser.add_argument("--agent", choices=sorted(DEFAULT_MODEL), default="opencode", help="who answers (default: opencode, with a free model)")
    parser.add_argument("--model", default="", help="the agent's model; for OpenCode see: opencode models")
    parser.add_argument("--judge", choices=sorted(DEFAULT_MODEL), default="", help="who compares (default: the same agent)")
    parser.add_argument("--judge-model", default="")
    parser.add_argument("--command", default="", help="any other agent that reads the question from its input")
    parser.add_argument("--judge-command", default="")
    parser.add_argument("--cases", nargs="+", metavar="PATTERN", default=[], help="only these cases, such as 'choose-*'")
    parser.add_argument("--at-once", type=int, default=3, help="cases at the same time (default: 3)")
    parser.add_argument("--minutes", type=float, default=8, help="time for one answer (default: 8)")
    parser.add_argument("--list", action="store_true", help="only show the cases")
    args = parser.parse_args()
    skill = ROOT / "skills" / args.skill
    cases = load(skill, args.cases)
    if not cases:
        parser.error("no case has such a name; see --list")
    agent = Agent("own", "", tuple(shlex.split(args.command))) if args.command else Agent(args.agent, args.model or DEFAULT_MODEL[args.agent])
    referee = Agent(args.judge, args.judge_model or DEFAULT_MODEL[args.judge]) if args.judge else agent._replace(model=args.judge_model or agent.model)
    referee = Agent("own", "", tuple(shlex.split(args.judge_command))) if args.judge_command else referee
    if args.list:
        print("\n".join(case.name for case in cases))
        print(f"\n{len(cases)} cases, {len(cases) * 3} questions: two answers and one judgement for each.")
        return 0
    for one in (agent, referee):
        if not shutil.which(one.command("")[0]):
            parser.error(f"{one.command('')[0]} isn't installed")
    print(f"{len(cases)} cases, {len(cases) * 3} questions. Answers: {agent}. Judge: {referee}.", flush=True)
    done: dict[str, Verdict] = {}
    with ThreadPoolExecutor(max(1, args.at_once)) as pool:
        for waiting in as_completed([pool.submit(measure, skill, case, agent, referee, args.minutes) for case in cases]):
            one = waiting.result()
            done[one.case.name] = one
            print(f"{one.case.name}: " + (one.problem or f"with {sum(one.holds['with'])}, without {sum(one.holds['without'])} of {len(one.case.statements)}; better: {one.better}"), flush=True)
    verdicts = [done[case.name] for case in cases]
    text, good = summary(args.skill, agent, referee, verdicts)
    report = write(ROOT / "reports" / "does-it-help" / args.skill, text, verdicts)
    print(f"\n{text}\nWritten to {report}")
    if LimitReached.said:
        left = " ".join(one.case.name for one in verdicts if one.problem)
        print(f"\nStopped early: {LimitReached.said}. Wait, or take another --agent, then run the rest:\n--cases {left}")
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())
