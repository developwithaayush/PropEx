# PropEx

PropEx stands for Propagation + Exposure. It is a tool that traces how CVE vulnerabilities spread across open-source dependency ecosystems and notifies the maintainers who are affected.

---

## The Problem

When a CVE is published for an open-source library, thousands of downstream projects are affected but most maintainers don't know. A single vulnerable package can silently propagate through layers of transitive dependencies across npm, PyPI, and Maven. By the time a maintainer discovers the issue, the exposure has already grown uncontrolled.

---

## What PropEx Does

PropEx traces transitive dependency trees across public repositories including npm, PyPI, and Maven. It identifies all affected downstream projects when a CVE is published, estimates exposure severity based on usage context and dependency depth, and automatically drafts patch-request issues so maintainers can be notified instantly.

---

## Features

CVE Ingestion — Accepts a CVE ID or vulnerable package and version range as input.

Dependency Graph Traversal — Recursively maps all projects that depend on the affected library, including transitive dependents.

Multi-Registry Support — Works across npm, PyPI, and Maven public registries.

Severity Scoring — Estimates exposure risk based on usage context and how deep the dependency sits in the tree.

Auto-Draft Issue Generator — Generates ready-to-post GitHub issue text for maintainers of affected projects.

Affected Project Report — Outputs a prioritized list of projects that need attention.

---

## How It Works

A CVE is published for a vulnerable package. PropEx ingests the CVE and identifies the affected package and version range. It then traverses the public registry dependency trees for npm, PyPI, and Maven to find every project that depends on the vulnerable package, both directly and transitively. Each affected project is scored for exposure severity based on how it uses the dependency and how deep the vulnerability sits. Finally, PropEx generates draft patch-request issues that can be posted directly to the affected project repositories to alert maintainers.

---

## Getting Started

Make sure you have Python 3.10 or above and Git installed.

Clone the repository and install dependencies:

git clone https://github.com/your-username/propex.git
cd propex
pip install -r requirements.txt

To trace a CVE across all registries:
python propex.py --cve CVE-2024-XXXXX

To trace a specific package and version:
python propex.py --package lodash --version "<4.17.21" --registry npm

To generate patch-request issue drafts:
python propex.py --cve CVE-2024-XXXXX --draft-issues

---

## Project Structure

core/ contains the main logic including CVE ingestion, dependency traversal, severity estimation, and issue drafting.

registries/ contains the adapters for npm, PyPI, and Maven.

output/issues/ is where the generated patch-request issue drafts are saved.

propex.py is the main CLI entry point.

---

## Contributing

Contributions are welcome. Please open an issue first to discuss what you would like to change. Fork the repo, create a feature branch, commit your changes, and open a Pull Request.

---

## License

This project is licensed under the MIT License. See the LICENSE file for details.

---
## Case Study

Folder Link : https://drive.google.com/drive/folders/1L1S_-ezdDiHSx-1ec35kYClGY8P55gB8?usp=drive_link

---

## Team

Built with love at [Hackathon Name] by [Your Team Name].
