import os
import re
import subprocess
from pathlib import Path

from qubership_pipelines_common_library.v1.execution.exec_command import ExecutionCommand


class GitCreateBranchCommand(ExecutionCommand):

    def _validate(self):
        names = ["paths.input.files",
                 "paths.output.params",
                 "params.branch"]
        if not self.context.validate(names):
            return False
        self.branch = str(self.context.input_param_get("params.branch")).strip()
        self.repo_dir = self.context.input_param_get("params.repo_dir", "repo")
        if os.path.isabs(self.repo_dir) or ".." in Path(self.repo_dir).parts:
            self.context.logger.error(f"Invalid 'params.repo_dir': '{self.repo_dir}' - must be a relative path inside input files folder")
            return False
        self.repo_path = Path(self.context.input_param_get("paths.input.files")).joinpath(self.repo_dir)
        if not (self.repo_path / ".git").exists():
            self.context.logger.error(f"Git repository not found at '{self.repo_path}'")
            return False
        result = subprocess.run(["git", "check-ref-format", "--branch", self.branch], capture_output=True, text=True)
        if result.returncode != 0:
            self.context.logger.error(f"Invalid branch name '{self.branch}': {self._sanitize(result.stderr)}")
            return False
        return True

    def _execute(self):
        self.context.logger.info(f"Running GitCreateBranchCommand - creating remote branch '{self.branch}' "
                                 f"from HEAD in '{self.repo_path}'...")
        result = subprocess.run(
            ["git", "-C", str(self.repo_path), "push", "origin", f"HEAD:refs/heads/{self.branch}"],
            capture_output=True, text=True,
            env={**os.environ, "GIT_TERMINAL_PROMPT": "0"},
        )
        if result.returncode != 0:
            self.context.logger.error(f"'git push' failed: {self._sanitize(result.stderr)}")
            self._exit(False, f"'git push' failed with exit code {result.returncode}")

        commit_sha = self._git("rev-parse", "HEAD")
        self.context.output_param_set("params.branch", self.branch)
        self.context.output_param_set("params.commit_sha", commit_sha)
        self.context.output_params_save()
        self.context.logger.info(f"Finished GitCreateBranchCommand - created '{self.branch}' @ {commit_sha}")

    def _sanitize(self, text):
        return re.sub(r"(://)[^/@\s]+@", r"\1***@", text or "")

    def _git(self, *args):
        result = subprocess.run(["git", "-C", str(self.repo_path), *args], capture_output=True, text=True)
        if result.returncode != 0:
            raise Exception(f"'git {' '.join(args)}' failed: {self._sanitize(result.stderr)}")
        return result.stdout.strip()
