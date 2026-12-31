CHANGELOG
=========

## 0.17.0 (2026-12-31)

- [#62](https://github.com/codeocean/codeocean-mcp-server/pull/62) feat: return `status` and `release_capsule` in capsule and pipeline search

## 0.16.0 (2026-12-16)

- [#59](https://github.com/codeocean/codeocean-mcp-server/pull/59) feat: forward the Space-ID request header to Code Ocean
- [#60](https://github.com/codeocean/codeocean-mcp-server/pull/60) fix: import Permissions from codeocean.models.components

## 0.15.1 (2026-11-23)

- [#57](https://github.com/codeocean/codeocean-mcp-server/pull/57) fix: bump mcp to 1.30.x

## 0.15.0 (2026-11-23)

- [#55](https://github.com/codeocean/codeocean-mcp-server/pull/55) feat: forward the Agent-Session-Id request header to Code Ocean

## 0.14.0 (2026-11-18)

- [#53](https://github.com/codeocean/codeocean-mcp-server/pull/53) feat: read file tails and pages with offset/limit
- [#51](https://github.com/codeocean/codeocean-mcp-server/pull/51) fix: keep the build off hatchling 1.32.1

## 0.13.1 (2026-09-16)

- [#49](https://github.com/codeocean/codeocean-mcp-server/pull/49) feat: take the log level from `LOG_LEVEL`

## 0.13.0 (2026-09-16)

- [#46](https://github.com/codeocean/codeocean-mcp-server/pull/46) fix: bump mcp to 1.29.x and refresh locked dependencies
- [#37](https://github.com/codeocean/codeocean-mcp-server/pull/37) feat: add capsule and pipeline release tools
- [#47](https://github.com/codeocean/codeocean-mcp-server/pull/47) feat: add permissions and Git sync tools
- **Minimum Code Ocean platform version updated to `4.8.0`.**

## 0.12.2 (2026-09-03)

- [#42](https://github.com/codeocean/codeocean-mcp-server/pull/42) fix: run synchronous tool bodies in a worker thread

## 0.12.1 (2026-08-28)

- [#40](https://github.com/codeocean/codeocean-mcp-server/pull/40) fix: apply `LOG_FORMAT` to uvicorn's own log records

## 0.12.0 (2026-08-27)

- [#38](https://github.com/codeocean/codeocean-mcp-server/pull/38) feat: serve over streamable HTTP with per-request credentials

## 0.11.0 (2026-03-09)

- [#35](https://github.com/codeocean/codeocean-mcp-server/pull/35) feat: add `delete_computation` tool to stop and delete computations

## 0.10.0 (2026-02-24)

- [#33](https://github.com/codeocean/codeocean-mcp-server/pull/33) feat: upgrade mcp package

## 0.9.1 (2026-02-04)

- [#31](https://github.com/codeocean/codeocean-mcp-server/pull/31) feat: clarify data asset attach tool usage

## 0.9.0 (2026-01-30)

- [#29](https://github.com/codeocean/codeocean-mcp-server/pull/29) feat: upgrade codeocean SDK to v0.14.0
- **Minimum Code Ocean platform version updated to `4.2.0`.**

## 0.8.2 (2026-01-29)

- [#27](https://github.com/codeocean/codeocean-mcp-server/pull/27) fix: update documentation for search results to include pagination details

## 0.8.1 (2026-01-28)

- fix: update documentation for CapsuleSearchResults and DataAssetSearchResults to reflect item_count

## 0.8.0 (2026-01-27)

- [#24](https://github.com/codeocean/codeocean-mcp-server/pull/24) feat: Token efficient search responses

## 0.7.2 (2025-12-27)

- [#20](https://github.com/codeocean/codeocean-mcp-server/pull/20) feat: custom log formatting

## 0.7.1 (2024-12-23)

- [#18](https://github.com/codeocean/codeocean-mcp-server/pull/18) chore: ruff format and dep update
- [#17](https://github.com/codeocean/codeocean-mcp-server/pull/17) fix: Handle dataclasses.MISSING properly in dataclass_to_pydantic

## 0.7.0 (2024-10-21)

- [#15](https://github.com/codeocean/codeocean-mcp-server/pull/15) feat: update codeocean sdk and search_pipelines tool

## 0.6.0 (2025-10-10)

- [#13](https://github.com/codeocean/codeocean-mcp-server/pull/13) feat: Updates for Code Ocean v4.0
- **Minimum Code Ocean platform version updated to `4.0.0`.** 

## 0.5.0 (2025-09-01)

- [#9](https://github.com/codeocean/codeocean-mcp-server/pull/9) feat: Updates for Code Ocean v3.9
- **Minimum Code Ocean platform version updated to `3.9.0`.** 

## 0.4.0 (2025-08-04)

- [#7](https://github.com/codeocean/codeocean-mcp-server/pull/7) fix: pin mcp package dependency

## 0.3.0 (2025-07-14)

- [#5](https://github.com/codeocean/codeocean-mcp-server/pull/5) feat: Add support for AI agent ID in server configuration
- [#4](https://github.com/codeocean/codeocean-mcp-server/pull/4) fix: ignore CI artifacts in sdist

## 0.2.0 (2025-07-02)

- [#2](https://github.com/codeocean/codeocean-mcp-server/pull/2) fix: return native client objects instead of Pydantic models

## 0.1.0 (2025-07-01)

- [#1](https://github.com/codeocean/codeocean-mcp-server/pull/1) Initial version
- **Minimum Code Ocean platform version updated to `3.6.0`.** 
