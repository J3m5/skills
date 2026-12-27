"""Run a supervised discovery worker directly or from the Harbor agent."""

import argparse
import asyncio
import json
import os
import time
from pathlib import Path

from tooling_cases import CASES
from tooling_harbor import DISCOVERY, INSTRUCTIONS, fixture

TRIALS = (*DISCOVERY, *CASES, *(name + "-guided" for name in CASES))


class ControlError(Exception):
    """No verified terminal result."""


async def run_worker(request, context=None):
    """The trusted launcher owns its children and has its own shorter deadline."""
    launcher = os.environ.get("TOOLING_WORKER", "")
    if not Path(launcher).is_absolute():
        raise ControlError("Set TOOLING_WORKER to an absolute executable path")
    payload = json.dumps(request).encode()
    start = time.monotonic_ns()
    try:
        proc = await asyncio.create_subprocess_exec(
            launcher,
            env={"PATH": os.defpath},
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.DEVNULL,
        )
    except OSError:
        raise ControlError("Cannot start the worker executable") from None
    try:
        data, _ = await proc.communicate(payload)
        elapsed = time.monotonic_ns() - start
    finally:
        if proc.returncode is None:
            proc.kill()
            await proc.wait()
    if proc.returncode:
        if context is not None:
            context.metadata = {"worker_exit": proc.returncode}
        raise ControlError("Worker failed")
    try:
        return json.loads(data), elapsed
    except ValueError:
        raise ControlError("Unreadable worker response") from None


def native_prompt(number):
    # Only the controller reads this file. Keep the rubric out of the executor.
    text = Path(__file__).with_name("tooling-scenarios.md").read_text()
    prompts, separator, _ = text.partition("## Review decisions")
    if not separator:
        raise ControlError("Missing discovery prompt boundary")
    lines = prompts.splitlines()
    starts = [i for i, line in enumerate(lines) if line.startswith(f"{number}. ")]
    if len(starts) != 1:
        raise ControlError("Expected one discovery prompt")
    start = starts[0]
    parts = [lines[start].split(". ", 1)[1]]
    for line in lines[start + 1 :]:
        if not line.startswith("    "):
            break
        parts.append(line.strip())
    return " ".join(parts)


def request_for(task):
    if task in DISCOVERY:
        instruction, files = fixture(task)
    elif task in TRIALS:
        guide, prompt, build = CASES[task.removesuffix("-guided")]
        if isinstance(prompt, int):
            prompt = native_prompt(prompt)
        prefix = f"${guide} " if task.endswith("-guided") else ""
        instruction = f"{prefix}{prompt}\n{INSTRUCTIONS}"
        files = build()
    else:
        raise ControlError("Unexpected discovery task")
    return {"task": task, "instruction": instruction, "files": files}


async def collect(task, directory):
    """Time the same request in both arms. Never grade the response here."""
    result, elapsed = await run_worker(request_for(task))
    answer = completed_answer(result)
    with (directory / "answer.txt").open("x", encoding="utf-8") as file:
        file.write(answer)
    with (directory / "worker.json").open("x") as file:
        json.dump({"task": task, "worker_ns": elapsed}, file)


def completed_answer(result):
    answer = result.get("answer") if isinstance(result, dict) else None
    if (
        not isinstance(answer, str)
        or not answer.strip()
        or result != {"terminal": "completed", "answer": answer}
    ):
        raise ControlError("Invalid worker response")
    return answer


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=TRIALS)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    args.directory.mkdir(mode=0o700)
    asyncio.run(collect(args.task, args.directory))
