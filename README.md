# Argos Video Generator

Argos Video Generator is an open-source, AI-powered studio designed to simplify the creation of cinematic, multi-shot video content from text and images.

![GitHub stars](https://img.shields.io/github/stars/scriptboyboy/Argos-Video-generator?style=flat-square)
![GitHub last commit](https://img.shields.io/github/last-commit/scriptboyboy/Argos-Video-generator?style=flat-square)
![GitHub language](https://img.shields.io/github/languages/top/scriptboyboy/Argos-Video-generator?style=flat-square)
![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=flat-square&logo=docker&logoColor=white)
![Node.js](https://img.shields.io/badge/Node.js-339933?style=flat-square&logo=nodedotjs&logoColor=white)
![GitHub Actions](https://img.shields.io/github/actions/workflow/status/scriptboyboy/Argos-Video-generator/test.yml?style=flat-square)

## Overview

Argos addresses the complexity of AI video production by providing a unified pipeline for scriptwriting, asset generation, and composition. It automates the transition from raw creative ideas to narrated, subtitled, multi-shot cinematic sequences, removing the need for manual orchestration of disparate AI tools.

## Features

* **Extended Cinematic Generation**: Seamlessly chains individual clips into longer, cohesive stories (20s–120s+).
* **Multi-Format Pipelines**: Supports specific workflows including manuscript-to-video, digital anchors, poetry videos, and multi-scene stories.
* **Intelligent Asset Handling**: Built-in support for reference images, audio overlays, and watermark application.
* **Production-Ready Composition**: Automated subtitle rendering, audio synchronization, and video concatenation using FFmpeg.
* **Resilient Execution**: Includes fast-retry policies, task management for long-running processes, and error classification.

## Tech stack

| Layer | Choice | Why it fits |
| :--- | :--- | :--- |
| Core Language | Python 3.10+ | Robust async I/O and scientific library support. |
| Video Engine | FFmpeg | Industry-standard for complex video processing and concatenation. |
| Task Queue | Custom Agent Logic | Manages stateful long-running generation tasks. |
| Infrastructure | Docker | Simplifies environment parity and deployment. |

## Getting started

### Prerequisites
* Python 3.10+
* FFmpeg installed on the host system
* Docker (optional, for containerized execution)

### Installation
```bash
git clone https://github.com/scriptboyboy/Argos-Video-generator.git
cd Argos-Video-generator
npm install
# Set up environment variables
cp .env.example .env
```

### Execution
For production, use the provided Docker script:
```bash
./docker-run.sh
```

For development via CLI:
```bash
node bin/cli.js --help
```

## Usage

Define your story and generate the output using the internal pipeline:

```javascript
// Example of triggering a pipeline via the CLI
node bin/cli.js --pipeline creative --input "A sunrise over the mountains"
```

![Workflow visualization placeholder](architecture-diagram.png)

## Testing

The repository uses GitHub Actions for automated testing. Core pipelines and logic are verified via workflows defined in `.github/workflows/test.yml`. Contributions should prioritize adding unit tests for new pipeline modules within the `core/` directory.

## Project structure

```text
.
├── core/            # Main logic: APIs, pipelines, and generators
├── bin/             # CLI entry points
├── docs/            # Development plans and system architecture
├── .github/         # CI/CD workflows and issue templates
└── docker-run.sh    # Container orchestration script
```

## Contributing

1. Open an issue to discuss significant changes before starting work.
2. Follow the established branch naming conventions defined in `CONTRIBUTING.md`.
3. Submit a Pull Request ensuring all existing CI tests pass.

## License

This project is licensed under the MIT License. See the `LICENSE` file for details.