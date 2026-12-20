"""Tests for bt-bridge installation via the bundled installer."""

from __future__ import annotations

from typing import TYPE_CHECKING
from unittest.mock import AsyncMock

import pytest

from bt_hub.services import systemd_service
from bt_hub.services.systemd_service import SystemdService

if TYPE_CHECKING:
    from pathlib import Path


class TestInstallBtBridge:
    """The web installer runs this repo's install.sh --bridge-only."""

    @pytest.mark.asyncio
    async def test_runs_bundled_installer(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        script = tmp_path / "install.sh"
        script.write_text("#!/bin/bash\n")
        monkeypatch.setattr(systemd_service, "_repo_root", lambda: tmp_path)

        service = SystemdService()
        service._run_command = AsyncMock(return_value=(0, "installed", ""))  # type: ignore[method-assign]

        result = await service.install_bt_bridge()

        assert result.success is True
        assert result.message == "bt-bridge installed successfully"
        assert result.output == "installed"
        service._run_command.assert_awaited_once_with(
            "sudo", str(script), "--bridge-only", timeout=300.0
        )

    @pytest.mark.asyncio
    async def test_missing_installer(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setattr(systemd_service, "_repo_root", lambda: tmp_path)

        service = SystemdService()
        service._run_command = AsyncMock()  # type: ignore[method-assign]

        result = await service.install_bt_bridge()

        assert result.success is False
        assert result.message == "Install script not found at install.sh"
        assert result.exit_code == -1
        service._run_command.assert_not_awaited()

    @pytest.mark.asyncio
    async def test_failed_install(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        (tmp_path / "install.sh").write_text("#!/bin/bash\n")
        monkeypatch.setattr(systemd_service, "_repo_root", lambda: tmp_path)

        service = SystemdService()
        service._run_command = AsyncMock(return_value=(1, "out", "boom"))  # type: ignore[method-assign]

        result = await service.install_bt_bridge()

        assert result.success is False
        assert result.message == "Installation failed"
        assert result.output == "out\nboom"

    @pytest.mark.asyncio
    async def test_permission_denied(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        (tmp_path / "install.sh").write_text("#!/bin/bash\n")
        monkeypatch.setattr(systemd_service, "_repo_root", lambda: tmp_path)

        service = SystemdService()
        service._run_command = AsyncMock(return_value=(1, "", "Permission denied"))  # type: ignore[method-assign]

        result = await service.install_bt_bridge()

        assert result.success is False
        assert result.message == "Permission denied - check sudoers configuration"
