"""Opt-in Harbor agent for the supervised, read-only tooling controls."""

import asyncio
import json
import os
import shlex
from pathlib import Path
from tempfile import TemporaryDirectory

from harbor.agents.base import BaseAgent
from tooling_harbor import DISCOVERY, TASKS, fixture


class ControlError(Exception):
    """No verified terminal result."""


class TurnInterrupted(ControlError):
    """Worker confirmed turn interruption and cleanup."""


class LabelAgent(BaseAgent):
    tasks = TASKS

    @staticmethod
    def name():
        return "supervised-label"

    def version(self):
        return "1"

    async def setup(self, environment):
        pass

    async def run(self, instruction, environment, context):
        task = environment.session_id.split("__", 1)[0]
        prompt, files = fixture(task)
        if task not in self.tasks or instruction != prompt:
            raise ControlError("Unexpected task or instruction")
        for path, content in files.items():
            result = await environment.exec(
                command="cat " + shlex.quote("/task/" + path)
            )
            if result.return_code or result.stdout != content:
                raise ControlError("Unexpected fixture")
        request = {"task": task, "instruction": instruction, "files": files}
        result = await run_worker(request, context)
        if result == {"terminal": "interrupted"}:
            context.metadata = result
            raise TurnInterrupted("Worker confirmed interruption")
        answer = result.get("answer") if isinstance(result, dict) else None
        if (
            not isinstance(answer, str)
            or not answer.strip()
            or result != {"terminal": "completed", "answer": answer}
        ):
            raise ControlError("Invalid worker response")
        context.metadata = {"terminal": "completed"}
        if task in DISCOVERY:
            with (self.logs_dir / "answer.txt").open("x", encoding="utf-8") as file:
                file.write(answer)
            return
        with TemporaryDirectory() as directory:
            path = Path(directory) / "answer"
            path.write_text(answer, encoding="utf-8")
            await environment.upload_file(path, "/tmp/answer")


class DiscoveryAgent(LabelAgent):
    tasks = DISCOVERY

    @staticmethod
    def name():
        return "supervised-discovery"


async def run_worker(request, context):
    """The trusted launcher owns its children and has its own shorter deadline."""
    launcher = os.environ.get("TOOLING_WORKER", "")
    if not Path(launcher).is_absolute():
        raise ControlError("Set TOOLING_WORKER to an absolute executable path")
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
        data, _ = await proc.communicate(json.dumps(request).encode())
    finally:
        if proc.returncode is None:
            proc.kill()
            await proc.wait()
    if proc.returncode:
        context.metadata = {"worker_exit": proc.returncode}
        raise ControlError("Worker failed")
    try:
        return json.loads(data)
    except ValueError:
        raise ControlError("Unreadable worker response") from None
