import logging
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

import yaml
import re


def strip_ansi_codes(text):
    """Remove ANSI escape codes from a string."""
    ansi_escape = re.compile(r'\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])')
    return ansi_escape.sub('', text)


QUBER_CLI = "qubership_cli_samples"


class TestSampleCLICommands(unittest.TestCase):

    def setUp(self):
        logging.info(os.getcwd())

    def test_help(self):
        output = subprocess.run(["python", QUBER_CLI, "--help"], capture_output = True, text = True)
        self.assertTrue("Commands:" in output.stdout + output.stderr)

    def test_run_sample(self):
        output = subprocess.run(["python", QUBER_CLI, "run-sample", "--context_path=./data/context.yaml"],
                                capture_output = True, text = True)
        with open('./data/result.yaml', 'r', encoding='utf-8') as file:
            result = yaml.safe_load(file)
            self.assertEqual(19,  result['params']['result'])

    def test_run_sample_with_input_params(self):
        output = subprocess.run(["python", QUBER_CLI, "run-sample", "--log-level=DEBUG", "-p params__param_1=11", "-p params__param_2=11"],
                                capture_output = True, text = True)
        match = re.search(r'.*paths.output.params: (.*)', output.stdout)
        if not match:
            raise Exception(f"Unexpected command execution result:\n{output.stdout + output.stderr}")
        with open(strip_ansi_codes(match.group(1)).strip(), 'r', encoding='utf-8') as file:
            result = yaml.safe_load(file)
            self.assertEqual(22,  result['params']['result'])

    def test_calc_sample(self):
        output = subprocess.run(["python", QUBER_CLI, "calc", "--context_path=./data/context2.yaml"],
                                capture_output = True, text = True)
        with open('./data/result_calc.yaml', 'r', encoding='utf-8') as file:
            result = yaml.safe_load(file)
            self.assertEqual(0.9,  result['params']['result_divide'])

    def test_calc_sample_with_input_params(self):
        output = subprocess.run(["python", QUBER_CLI, "calc", "--log-level=DEBUG", "-s params.param_1=9", "-s params.param_2=10",
                                 "-p params.operation=multiply", "-p params.result_name=result_divide"],
                                capture_output=True, text=True)
        match = re.search(r'.*paths.output.params: (.*)', output.stdout)
        if not match:
            raise Exception(f"Unexpected command execution result:\n{output.stdout + output.stderr}")
        with open(strip_ansi_codes(match.group(1)).strip(), 'r', encoding='utf-8') as file:
            result = yaml.safe_load(file)
            self.assertEqual(90, result['params']['result_divide'])

    def test_validate_dependencies(self):
        output = subprocess.run(["python", QUBER_CLI, "validate-dependencies", "-s params.test_param=123"], capture_output = True, text = True)
        print(output.stdout)
        print(output.stderr)
        self.assertEqual(0, output.returncode)
        self.assertTrue("Clients import time" in output.stdout + output.stderr)

    def test_git_create_branch(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            seed = tmp / "seed"
            repo = tmp / "files" / "repo"
            params = tmp / "params.yaml"
            context = tmp / "context.yaml"
            output = tmp / "output.yaml"
            repo.parent.mkdir(parents=True)

            subprocess.run(["git", "init", "-q", str(seed)], check=True)
            subprocess.run(["git", "-C", str(seed), "config", "user.email", "test@example.com"], check=True)
            subprocess.run(["git", "-C", str(seed), "config", "user.name", "test"], check=True)
            (seed / "file.txt").write_text("content")
            subprocess.run(["git", "-C", str(seed), "add", "file.txt"], check=True)
            subprocess.run(["git", "-C", str(seed), "commit", "-q", "-m", "initial"], check=True)
            subprocess.run(["git", "clone", "-q", str(seed), str(repo)], check=True)

            params.write_text(yaml.safe_dump({
                "kind": "AtlasModuleParamsInsecure",
                "apiVersion": "v1",
                "params": {"branch": "test/branch"},
            }))
            context.write_text(yaml.safe_dump({
                "kind": "AtlasModuleContextDescriptor",
                "apiVersion": "v1",
                "paths": {
                    "input": {"params": str(params), "files": str(tmp / "files")},
                    "output": {"params": str(output)},
                },
            }))
            result = subprocess.run(["python", QUBER_CLI, "git-create-branch", f"--context_path={context}"],
                                    capture_output=True, text=True)
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)

            pushed_sha = subprocess.run(["git", "-C", str(seed), "rev-parse", "refs/heads/test/branch"],
                                        capture_output=True, text=True, check=True).stdout.strip()
            head_sha = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"],
                                      capture_output=True, text=True, check=True).stdout.strip()
            self.assertEqual(head_sha, pushed_sha)

            params = yaml.safe_load(output.read_text())
            self.assertEqual("test/branch", params["params"]["branch"])
            self.assertEqual(head_sha, params["params"]["commit_sha"])


if __name__ == '__main__':
    unittest.main()
