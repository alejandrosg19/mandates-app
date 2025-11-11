# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/), and this project adheres
to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.5.3] - 2025-11-11

### Fixed

- Fix genai response in messages [`BARI-27108`](https://mercadolibre.atlassian.net/browse/BARI-27108)

## [0.5.2] - 2025-11-07

### Fixed

- Fix genai bug [`BARI-27010`](https://mercadolibre.atlassian.net/browse/BARI-27010)

## [0.5.1] - 2025-10-27

### Dependency Upgrades

- Upgrade fury dependencies [`BARI-26328`](https://mercadolibre.atlassian.net/browse/BARI-26328)

## [0.5.0] - 2025-09-04

### Added

- Add context to genai [`BARI-24619`](https://mercadolibre.atlassian.net/browse/BARI-24619)

## [0.4.9] - 2025-08-12

## [0.4.8] - 2025-07-22

### Added

- Update pypi dependencies [`BARI-22766`](https://mercadolibre.atlassian.net/browse/BARI-22766)

## [0.4.7] - 2025-07-16

### Added

- Add chat with llm [`BARI-22549`](https://mercadolibre.atlassian.net/browse/BARI-22549)

### Changed

- Change implementation to generate analyses of mandates with llm [`BARI-22489`](https://mercadolibre.atlassian.net/browse/BARI-22489)

## [0.4.6] - 2025-05-20

### Fixed

- Fix trailing spaces in the column names of the 'users' table

## [0.4.5] - 2025-05-20

### Fixed

- Fix hyperlink

## [0.4.4] - 2025-05-16

### Fixed

- Fix change way ro return shared link value
- Fix bug button not found [`BARI-20285`](https://mercadolibre.atlassian.net/browse/BARI-20285)
- Fix error timeout in scope [`BARI-19695`](https://mercadolibre.atlassian.net/browse/BARI-19695)

## [0.4.3] - 2025-03-21

- Fix traceability [`BARI-19113`](https://mercadolibre.atlassian.net/browse/BARI-19113)

## [0.4.2] - 2025-03-18

### Added

- Add validation in word 'url' [`BARI-18915`](https://mercadolibre.atlassian.net/browse/BARI-18915)
- Add retry mechanism when generate analysis. [`BARI-18632`](https://mercadolibre.atlassian.net/browse/BARI-18632)

### Fixed

- Fix mandates downloading for mastercard.
- Fix traceability non-compliance [`BARI-19113`](https://mercadolibre.atlassian.net/browse/BARI-19113)

## [0.4.1] - 2025-02-19

### Fixed

- Fix loggers in assistants [`BARI-18082`](https://mercadolibre.atlassian.net/browse/BARI-18082)
- Dependencies from fury dependency catalog.

## [0.4.0] - 2025-01-14

### Added

- Add mastercard download files job. [`BARI-16601`](https://mercadolibre.atlassian.net/browse/BARI-16601)
- Add visa download files job. [`BARI-16602`](https://mercadolibre.atlassian.net/browse/BARI-16602)
- Add brand to table questions.

### Fixed

- Fix filters for mastercard url bundle files.

### Changed

- Impprove assistants class.

## [0.3.3] - 2024-11-28

### Fix

- Fix MySQL reconnections everytime that may cause http latency, reusing the connection if it is already open.

## [0.3.2] - 2024-11-20

### Fix

- Add llm configuration via fury configs.

## [0.3.1] - 2024-11-20

### Fix

- Lowercase assistants url for direct access to chat with document.

## [0.3.0] - 2024-11-19

### Added

- Order releases in descending mode to show first the last added item.

## [0.2.0] - 2024-11-11

### Changed

- Remove unnecesary use of typing.List and typing.Dict and use `list` and `dict` instead.
- Change json body response of analysis results. [`BARI-15628`](https://mercadolibre.atlassian.net/browse/BARI-15628)
- Remove brand column from releases table and add it to domains table. [`BARI-15661`](https://mercadolibre.atlassian.net/browse/BARI-15661)
- Update swagger.yaml. [`BARI-15663`](https://mercadolibre.atlassian.net/browse/BARI-15663)
- Add get latest release endpoint. [`BARI-15689`](https://mercadolibre.atlassian.net/browse/BARI-15689)

## [0.1.5] - 2024-10-31

### Changed

- Add changes to the analysis endpoint. [`BARI-15093`](https://mercadolibre.atlassian.net/browse/BARI-15093)

## [0.1.4] - 2024-10-15

### Fixed

- Fix and test endpoints. [`BARI-14726`](https://mercadolibre.atlassian.net/browse/BARI-14726)

### Changed

- Refactor code to comply with best practices. [`BARI-14315`](https://mercadolibre.atlassian.net/browse/BARI-14315)

## [0.1.0] - 2024-07-09

### Added

- Mandates frontend and API's.
