# -*- coding: utf-8 -*-
import os
import subprocess
from unittest.mock import MagicMock, patch

import pytest

from helpers.upgrading import Upgrading
from .utils import mock_read_config as read_config


@pytest.mark.parametrize(
    'folders, expected',
    [
        (['requirements'], 'pip sync requirements/dev_requirements.txt'),
        (
            ['dependencies/pip'],
            'pip sync dependencies/pip/dev_requirements.txt',
        ),
        (
            ['requirements', 'dependencies/pip'],
            'pip sync requirements/dev_requirements.txt',
        ),
        ([], ''),
    ],
)
def test_dev_mode_syncs_kpi_requirements(tmp_path, folders, expected):
    config = read_config()
    config._Config__dict['dev_mode'] = True

    with (
        patch(
            'helpers.upgrading.subprocess.run',
            return_value=MagicMock(returncode=0),
        ) as mock_run,
        patch('helpers.upgrading.CLI.run_command', return_value='False\tFalse'),
    ):
        Upgrading.migrate_single_to_two_databases(config)
    shell_command = mock_run.call_args.args[0][-3:]

    kpi_dir = tmp_path / 'kpi'
    kpi_dir.mkdir()
    for folder in folders:
        (kpi_dir / folder).mkdir(parents=True)
        (kpi_dir / folder / 'dev_requirements.txt').touch()

    bin_dir = tmp_path / 'bin'
    bin_dir.mkdir()
    fake_uv = bin_dir / 'uv'
    fake_uv.write_text('#!/bin/sh\necho "$@"\n')
    fake_uv.chmod(0o755)

    result = subprocess.run(
        shell_command,
        cwd=kpi_dir,
        env={'PATH': f'{bin_dir}{os.pathsep}{os.environ["PATH"]}'},
        capture_output=True,
        text=True,
        check=True,
    )
    assert result.stdout.strip() == expected
