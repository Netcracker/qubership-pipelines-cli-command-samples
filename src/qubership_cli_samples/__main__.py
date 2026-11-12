import time
start_time = time.perf_counter()
import os, sys, click, logging
from qubership_pipelines_common_library.v1.utils.utils_cli import utils_cli
from qubership_pipelines_common_library.v1.utils.utils_string import UtilsString

ENABLE_PROFILER_STATS = UtilsString.convert_to_bool(os.getenv('PIPELINES_DECLARATIVE_EXECUTOR_ENABLE_PROFILER_STATS', False))


@click.group(chain=True)
def cli():
    current_path = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, current_path)


@cli.command("run-sample")
@utils_cli
def __run_sample(**kwargs):
    from qubership_cli_samples.sample_command import SampleStandaloneExecutionCommand
    command = SampleStandaloneExecutionCommand(**kwargs)
    command.run()


@cli.command("calc")
@utils_cli
def __calc(**kwargs):
    from qubership_cli_samples.sample_command import CalcCommand
    command = CalcCommand(**kwargs)
    command.run()


@cli.command("spam")
@utils_cli
def __spam(**kwargs):
    if ENABLE_PROFILER_STATS:
        logging.info(f"Common imports: {(time.perf_counter() - start_time) * 1_000} ms")
        start_cmd_import = time.perf_counter()
        from qubership_cli_samples.sample_command import GenerateTestOutputParamsCommand
        logging.info(f"Cmd import: {(time.perf_counter() - start_cmd_import) * 1_000} ms")
        start_cmd = time.perf_counter()
        try:
            command = GenerateTestOutputParamsCommand(**kwargs)
            command.run()
        finally:
            logging.info(f"Cmd run time: {(time.perf_counter() - start_cmd) * 1_000} ms")
    else:
        from qubership_cli_samples.sample_command import GenerateTestOutputParamsCommand
        command = GenerateTestOutputParamsCommand(**kwargs)
        command.run()
        return


@cli.command("spam-files")
@utils_cli
def __spam_files(**kwargs):
    if ENABLE_PROFILER_STATS:
        logging.info(f"Common imports: {(time.perf_counter() - start_time) * 1_000} ms")
        start_cmd_import = time.perf_counter()
        from qubership_cli_samples.sample_command import GenerateTestOutputFilesCommand
        logging.info(f"Cmd import: {(time.perf_counter() - start_cmd_import) * 1_000} ms")
        start_cmd = time.perf_counter()
        try:
            command = GenerateTestOutputFilesCommand(**kwargs)
            command.run()
        finally:
            logging.info(f"Cmd run time: {(time.perf_counter() - start_cmd) * 1_000} ms")
    else:
        from qubership_cli_samples.sample_command import GenerateTestOutputFilesCommand
        command = GenerateTestOutputFilesCommand(**kwargs)
        command.run()
        return


@cli.command("spam-module-report")
@utils_cli
def __spam_module_report(**kwargs):
    if ENABLE_PROFILER_STATS:
        logging.info(f"Common imports: {(time.perf_counter() - start_time) * 1_000} ms")
        start_cmd_import = time.perf_counter()
        from qubership_cli_samples.sample_command import GenerateTestModuleReportCommand
        logging.info(f"Cmd import: {(time.perf_counter() - start_cmd_import) * 1_000} ms")
        start_cmd = time.perf_counter()
        try:
            command = GenerateTestModuleReportCommand(**kwargs)
            command.run()
        finally:
            logging.info(f"Cmd run time: {(time.perf_counter() - start_cmd) * 1_000} ms")
    else:
        from qubership_cli_samples.sample_command import GenerateTestModuleReportCommand
        command = GenerateTestModuleReportCommand(**kwargs)
        command.run()
        return


@cli.command("system-load-test")
@utils_cli
def __system_load_test(**kwargs):
    if ENABLE_PROFILER_STATS:
        logging.info(f"Common imports: {(time.perf_counter() - start_time) * 1_000} ms")
        start_cmd_import = time.perf_counter()
        from qubership_cli_samples.debug.system_load_commands import SystemLoadTestCommand
        logging.info(f"Cmd import: {(time.perf_counter() - start_cmd_import) * 1_000} ms")
        start_cmd = time.perf_counter()
        try:
            command = SystemLoadTestCommand(**kwargs)
            command.run()
        finally:
            logging.info(f"Cmd run time: {(time.perf_counter() - start_cmd) * 1_000} ms")
    else:
        from qubership_cli_samples.debug.system_load_commands import SystemLoadTestCommand
        command = SystemLoadTestCommand(**kwargs)
        command.run()
        return


@cli.command("list-minio-files")
@utils_cli
def __list_minio_files(**kwargs):
    from qubership_cli_samples.minio_commands import ListMinioBucketObjectsCommand
    command = ListMinioBucketObjectsCommand(**kwargs)
    command.run()


@cli.command("umbrella-test")
@utils_cli
def __umbrella_test(**kwargs):
    from qubership_cli_samples.umbrella_test.umbrella_command import UmbrellaCommand
    command = UmbrellaCommand(folder_path="./RESULTS_FOLDER", input_params={"systems": {"gitlab": {"url": "https://gitlab.com"}}})
    command.run()


@cli.command("download-file")
@utils_cli
def __download_file(**kwargs):
    from qubership_cli_samples.file_processing.file_commands import DownloadFileExecutionCommand
    command = DownloadFileExecutionCommand(**kwargs)
    command.run()


@cli.command("analyze-file")
@utils_cli
def __analyze_file(**kwargs):
    from qubership_cli_samples.file_processing.file_commands import AnalyzeFileExecutionCommand
    command = AnalyzeFileExecutionCommand(**kwargs)
    command.run()


@cli.command("generate-context-from-env")
@click.option('--context_folder', required=True, type=str, help="Path to context folder to create")
@utils_cli
def __generate_context_from_env(context_folder, **kwargs):
    from qubership_cli_samples.file_processing.file_commands import GenerateContextFromEnv
    command = GenerateContextFromEnv(input_params={"params": {"context_folder": context_folder}})
    command.run()


@cli.command("generate-html-report")
@utils_cli
def __generate_html_report(**kwargs):
    from qubership_cli_samples.report.report_command import BuildReport
    command = BuildReport(**kwargs)
    command.run()


@cli.command("github-run-pipeline")
@utils_cli
def __github_run_pipeline(**kwargs):
    from qubership_pipelines_common_library.v2.github.github_run_pipeline_command import GithubRunPipeline
    command = GithubRunPipeline(**kwargs)
    command.run()


@cli.command("gitlab-run-pipeline")
@utils_cli
def __gitlab_run_pipeline(**kwargs):
    from qubership_pipelines_common_library.v2.gitlab.gitlab_run_pipeline_command import GitlabRunPipeline
    from qubership_pipelines_common_library.v2.gitlab.custom_extensions import GitlabModulesOpsPipelineDataImporter, GitlabDOBPParamsPreExt
    command = GitlabRunPipeline(**kwargs, pipeline_data_importer=GitlabModulesOpsPipelineDataImporter(), pre_execute_actions=[GitlabDOBPParamsPreExt()])
    command.run()


@cli.command("jenkins-run-pipeline")
@utils_cli
def __jenkins_run_pipeline(**kwargs):
    from qubership_pipelines_common_library.v2.jenkins.jenkins_run_pipeline_command import JenkinsRunPipeline
    command = JenkinsRunPipeline(**kwargs)
    command.run()


@cli.command("podman-run-image")
@utils_cli
def __podman_run_image(**kwargs):
    from qubership_pipelines_common_library.v2.podman.podman_command import PodmanRunImage
    command = PodmanRunImage(**kwargs)
    command.run()


@cli.command("download-artifact")
@utils_cli
def __download_artifact(**kwargs):
    from qubership_pipelines_common_library.v2.pipelines.download_artifact_command import DownloadArtifact
    command = DownloadArtifact(**kwargs)
    command.run()


@cli.command("validate-dependencies")
@utils_cli
def __validate_dependencies(**kwargs):
    from qubership_cli_samples.debug.validate_dependencies_command import ValidateDependenciesCommand
    command = ValidateDependenciesCommand(**kwargs)
    command.run()


@cli.command("debug")
@utils_cli
def __debug(**kwargs):
    from qubership_cli_samples.debug.debug_command import DebugCommand
    command = DebugCommand(**kwargs)
    command.run()


@cli.command("semver-bump")
@utils_cli
def __semver_bump(**kwargs):
    from qubership_cli_samples.utility.semver_bump_command import SemverBumpCommand
    command = SemverBumpCommand(**kwargs)
    command.run()


@cli.command("json-extract")
@utils_cli
def __json_extract(**kwargs):
    from qubership_cli_samples.utility.json_extract_command import JsonExtractCommand
    command = JsonExtractCommand(**kwargs)
    command.run()


@cli.command("git-clone")
@utils_cli
def __git_clone(**kwargs):
    from qubership_cli_samples.utility.git_clone_command import GitCloneCommand
    command = GitCloneCommand(**kwargs)
    command.run()


@cli.command("git-create-branch")
@utils_cli
def __git_create_branch(**kwargs):
    from qubership_cli_samples.utility.git_create_branch_command import GitCreateBranchCommand
    command = GitCreateBranchCommand(**kwargs)
    command.run()


@cli.command("envgene-run")
@utils_cli
def __envgene_run(**kwargs):
    from qubership_cli_samples.envgene.envgene_command import EnvGeneRunCommand
    command = EnvGeneRunCommand(**kwargs)
    command.run()
