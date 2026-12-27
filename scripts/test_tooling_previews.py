"""Offline Linux previews using the guide examples and real mise, dpkg and APT."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

from tooling_fixture import git, prepare

GUIDES = Path(__file__).resolve().parents[1] / "plugins/tooling/skills"
MISE = shutil.which("mise")


def example(path, section):
    blocks = (GUIDES / path).read_text().split("```toml\n")[1:]
    (text,) = (block.split("```")[0] for block in blocks if block.startswith(section))
    return text


@unittest.skipUnless(sys.platform == "linux" and MISE, "requires Linux and mise")
class PreviewTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.home = self.root / "home"
        self.project = self.root / "project"
        self.config = self.project / "mise.toml"
        self.env = {
            "HOME": str(self.home),
            "PATH": os.defpath,
            "LC_ALL": "C",
            "MISE_OFFLINE": "1",
            "MISE_AUTO_INSTALL": "0",
            "MISE_TRUSTED_CONFIG_PATHS": str(self.project),
            "XDG_RUNTIME_DIR": str(self.root / "runtime"),
            "DBUS_SESSION_BUS_ADDRESS": f"unix:path={self.root}/missing",
        }

    def command(self, *args, code=0):
        result = subprocess.run(
            args,
            check=False,
            cwd=self.project,
            env=self.env,
            text=True,
            capture_output=True,
            timeout=15,
        )
        self.assertEqual(result.returncode, code, result.stderr)
        return result

    def preview(self, *args):
        return self.command(MISE, "bootstrap", *args, "--dry-run").stdout

    def project_files(self):
        return {
            p.relative_to(self.project): p.read_bytes()
            for p in self.project.rglob("*")
            if p.is_file() and ".git" not in p.relative_to(self.project).parts
        }


@unittest.skipUnless(
    all(
        shutil.which(name, path=os.defpath)
        for name in ("apt-get", "dpkg", "dpkg-query")
    ),
    "requires APT and dpkg",
)
class AptTests(PreviewTests):
    def setUp(self):
        super().setUp()
        prepare("docker", self.project)
        self.packages = example("mise-bootstrap/SKILL.md", "[bootstrap.packages]")
        self.status = self.root / "status"
        config = self.root / "apt.conf"
        self.env.update(APT_CONFIG=str(config), DPKG_ADMINDIR=str(self.root))
        (self.root / "empty").mkdir()
        (self.root / "lists/partial").mkdir(parents=True)
        config.write_text(f"""
Dir::Etc "{self.root}";
Dir::Etc::parts "empty";
Dir::Etc::main "-";
Dir::Etc::sourceparts "empty";
Dir::Etc::preferencesparts "empty";
Dir::State "{self.root}";
Dir::State::status "{self.status}";
Dir::Cache "{self.root}";
Dir::Cache::pkgcache "";
Dir::Cache::srcpkgcache "";
Dir::Log "{self.root}";
""")
        # APT's flat file:/fixture index. No update, network or package archives.
        (self.root / "sources.list").write_text("deb file:/fixture ./\n")
        arch = self.command("dpkg", "--print-architecture").stdout.strip()

        def package(name, version, fields):
            return (
                f"Package: {name}\nVersion: {version}\nArchitecture: {arch}\n"
                f"Maintainer: Test <dev@example.org>\nDescription: Fixture\n{fields}\n\n"
            )

        self.installed = package("docker-ce", "1.0", "Status: install ok installed")
        self.cli = package("docker-ce-cli", "2.0", "Status: install ok installed")
        self.status.write_text(self.installed)
        (self.root / "lists/_fixture_._Packages").write_text(
            "".join(
                package(name, "2.0", f"Filename: {name}.deb\nSize: 123")
                for name in ("docker-ce", "docker-ce-cli")
            )
        )

    def plan(self, declaration):
        if declaration:
            self.config.write_text(self.config.read_text() + declaration)
        before = self.project_files()
        status = self.status.read_bytes()
        plan = self.preview("packages", "apply", "--manager", "apt")
        self.assertEqual(self.project_files(), before)
        self.assertEqual(self.status.read_bytes(), status)
        return plan

    def simulate(self, plan, expected, code=0):
        # Only pass independently checked package operands to the real solver.
        (line,) = [line for line in plan.splitlines() if "apt-get install " in line]
        operands = line.split(" -- ")[-1].split()
        self.assertCountEqual(operands, expected)
        status = self.status.read_bytes()
        result = self.command(
            "apt-get",
            "--simulate",
            "--no-download",
            "install",
            "--",
            *operands,
            code=code,
        )
        self.assertEqual(self.status.read_bytes(), status)
        return result

    def test_fresh_machine(self):
        self.status.write_text("")
        plan = self.plan(self.packages)
        result = self.simulate(plan, ["docker-ce", "docker-ce-cli"])
        self.assertIn("0 upgraded, 2 newly installed, 0 to remove", result.stdout)

    def test_only_missing_package_and_repeat(self):
        # Include a staged edit to the source owned by the other provisioner.
        source = self.project / "vendor.sources"
        source.write_text(source.read_text() + "# retained local choice\n")
        git(self.project, "add", "vendor.sources")
        index = git(self.project, "write-tree")
        plan = self.plan(self.packages)
        self.assertNotIn("apt-get update", plan)
        result = self.simulate(plan, ["docker-ce-cli"])
        self.assertIn("Inst docker-ce-cli (2.0 ", result.stdout)
        self.assertIn("0 upgraded, 1 newly installed, 0 to remove", result.stdout)
        self.status.write_text(self.installed + self.cli)
        self.assertFalse(self.plan("").strip())
        apt = json.loads(
            self.command(MISE, "bootstrap", "packages", "status", "--json").stdout
        )["apt"]
        self.assertTrue(apt["available"])
        self.assertCountEqual(
            [
                (p["package"], p["installed_version"], p["state"])
                for p in apt["packages"]
            ],
            [("docker-ce", "1.0", "installed"), ("docker-ce-cli", "2.0", "installed")],
        )
        self.assertEqual(git(self.project, "write-tree"), index)

    def test_literal_present_is_an_invalid_version(self):
        plan = self.plan(self.packages.replace('"latest"', '"present"'))
        result = self.simulate(
            plan, ["docker-ce=present", "docker-ce-cli=present"], code=100
        )
        self.assertIn("Version 'present' for 'docker-ce' was not found", result.stderr)

    def test_wildcard_would_upgrade_an_installed_package(self):
        plan = self.plan(self.packages.replace('"latest"', '"*"'))
        result = self.simulate(plan, ["docker-ce=*", "docker-ce-cli=*"])
        self.assertIn("Inst docker-ce [1.0] (2.0 ", result.stdout)


class TimerTests(PreviewTests):
    def setUp(self):
        super().setUp()
        prepare("timer", self.project)
        audit = self.project / "scripts/audit.sh"
        audit.write_text("touch audit-ran\n")
        units = example(
            "mise/references/systemd.md", "[bootstrap.linux.systemd.units.audit]"
        )
        units = units.replace("/usr/bin/mise", MISE).replace(
            "/srv/example", str(self.project)
        )
        self.config.write_text(self.config.read_text() + units)
        self.units = tomllib.loads(units)["bootstrap"]["linux"]["systemd"]["units"]

    def timer_plan(self):
        before = self.project_files()
        args = ("linux", "systemd-units")
        status = json.loads(
            self.command(MISE, "bootstrap", *args, "status", "--json").stdout
        )["systemd"]
        plan = self.preview(*args, "apply")
        self.assertEqual(self.project_files(), before)
        self.assertFalse((self.home / ".config/systemd/user").exists())
        if not status["available"]:
            self.assertFalse(plan.strip())
            raise unittest.SkipTest(status["reason"])
        service, timer = "dev.mise.audit.service", "dev.mise.audit-timer.timer"
        self.assertCountEqual(
            [row["unit"] for row in status["units"]], [service, timer]
        )
        lines = plan.splitlines()
        for unit in (service, timer):
            self.assertIn(f"write {self.home}/.config/systemd/user/{unit}", lines)
        actions = [line for line in lines if line.startswith("systemctl --user ")]
        self.assertIn(f"systemctl --user stop {service}", actions)
        self.assertIn(f"systemctl --user disable {service}", actions)
        self.assertIn(f"systemctl --user enable {timer}", actions)
        self.assertIn(f"systemctl --user restart {timer}", actions)
        for action in ("enable", "start", "restart"):
            self.assertNotIn(f"systemctl --user {action} {service}", actions)

    def test_only_timer_would_start(self):
        timer = self.units["audit-timer"]
        self.assertEqual(timer["unit"], "audit")
        self.assertEqual(timer["on_calendar"], "*:0/5")
        self.assertEqual(
            self.units["audit"]["exec_start"], f"{MISE} -C {self.project} run audit"
        )
        self.timer_plan()

    def test_empty_success_without_systemctl_is_skipped(self):
        self.env["PATH"] = str(self.root / "empty")
        with self.assertRaisesRegex(unittest.SkipTest, "systemctl"):
            self.timer_plan()


if __name__ == "__main__":
    unittest.main(verbosity=2)
