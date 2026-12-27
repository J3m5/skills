"""Opt-in Harbor agent for the supervised, read-only tooling controls."""

import shlex
from pathlib import Path
from tempfile import TemporaryDirectory

from harbor.agents.base import BaseAgent
from tooling_harbor import DISCOVERY, TASKS, fixture
from tooling_worker import ControlError, collect, completed_answer, run_worker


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
        if task in DISCOVERY:
            await collect(task, self.logs_dir)
            context.metadata = {"terminal": "completed"}
            return
        request = {"task": task, "instruction": instruction, "files": files}
        result, _ = await run_worker(request, context)
        if result == {"terminal": "interrupted"}:
            context.metadata = result
            raise TurnInterrupted("Worker confirmed interruption")
        answer = completed_answer(result)
        context.metadata = {"terminal": "completed"}
        with TemporaryDirectory() as directory:
            path = Path(directory) / "answer"
            path.write_text(answer, encoding="utf-8")
            await environment.upload_file(path, "/tmp/answer")


class DiscoveryAgent(LabelAgent):
    tasks = DISCOVERY

    @staticmethod
    def name():
        return "supervised-discovery"
