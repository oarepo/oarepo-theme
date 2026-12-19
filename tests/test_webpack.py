# SPDX-FileCopyrightText: 2025 CESNET z.s.p.o
# SPDX-License-Identifier: MIT

"""OARepo theme test suite for webpack integration."""

from __future__ import annotations

from importlib.metadata import entry_points

from flask import current_app
from flask_webpackext import WebpackBundle, current_webpack
from invenio_assets.webpack import WebpackThemeBundle


def enumerate_assets():
    asset_dirs = []
    generated_paths = []
    aliases = {}
    themes = current_app.config["APP_THEME"] or ["semantic-ui"]
    project = current_webpack.project
    if hasattr(project, "generated_paths"):
        generated_paths += project.generated_paths

    for ep in entry_points(group="invenio_assets.webpack"):
        webpack = ep.load()
        if isinstance(webpack, WebpackThemeBundle):
            for wp_theme_name, wp_theme in webpack.themes.items():
                if wp_theme_name in themes:
                    asset_dirs.append(wp_theme.path)
                    if hasattr(wp_theme, "generated_paths"):
                        generated_paths += list(set(wp_theme.generated_paths) - set(generated_paths))
                    aliases.update(wp_theme.aliases)
        elif isinstance(webpack, WebpackBundle):
            asset_dirs.append(webpack.path)
            if hasattr(webpack, "generated_paths"):
                generated_paths += list(set(webpack.generated_paths) - set(generated_paths))
            aliases.update(webpack.aliases)
        else:
            raise TypeError(f"Unsupported webpack bundle {ep.value!r}: {type(webpack)!r}")
    return aliases, asset_dirs, generated_paths


def test_webpack_themes(ui_app):
    with ui_app.app_context():
        aliases, _asset_dirs, generated_paths = enumerate_assets()
        assert "../../theme.config$" in aliases
        assert "../../less/site" in aliases
        assert "../../less" in aliases
        assert "@less" in aliases
        assert "themes/oarepo" in aliases
        assert generated_paths == []
