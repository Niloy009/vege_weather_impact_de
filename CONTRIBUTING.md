# Contributing to The Impact of Weather on Outdoor and Protected Vegetable Cultivation in Brandenburg (2010–2024)

Thank you for your interest in contributing! We welcome improvements, bug fixes, and suggestions that help make this project more robust and user-friendly. This guide outlines how to get involved.

---

## Code of Conduct

Please adhere to the [Contributor Covenant Code of Conduct](CONDUCT.md) in all interactions.

---

## Getting Started

1. **Fork the repository** on GitHub.
2. **Clone** your fork locally:
   ```bash
    git clone https://gitup.uni-potsdam.de/saharoy/vegetable_yields_weather_impacts.git
    cd vegetable_yields_weather_impacts
   ```
3. **Set up** the development environment:
   - **Conda**:
     ```bash
     conda env create -f environment.yml
     conda activate rse-group-1
     ```
   - **pip/virtualenv**:
     ```bash
     python -m venv .venv
     source .venv/bin/activate
     pip install -r requirements.txt
     ```
---

## Workflow

1. **Create a new branch** for your work:
   ```bash
   git checkout -b feature/my-new-feature
   ```
2. **Make your changes** in code, tests, or documentation.
3. **Write tests** for new functionality or bug fixes. Ensure existing tests pass:
   ```bash
   pytest -q
   ```
4. **Stage and commit** your changes with a clear, descriptive message:
   ```bash
   git add <files>
   git commit -m "feat(parser): add support for new file format"
   ```
5. **Push** your branch to your fork:
   ```bash
   git push origin feature/my-new-feature
   ```
6. **Open a Pull Request** (PR) against `main` in the upstream repository. Describe:
   - The problem you’re solving
   - The approach you took
   - Any relevant details or screenshots

---

## Coding Guidelines

- **Follow PEP8**: Use consistent indentation, naming, and docstrings.
- **Type hints**: Add type annotations where it improves clarity.
- **Logging**: Use the module-level `logger` for messages (`logger.info`, `logger.warning`, etc.).
- **Documentation**: Update docstrings and the README if you add or change functionality.

---

## Testing

- **pytest**: All code must be accompanied by tests.
- **Coverage**: Strive for high coverage of new features and edge cases.
- **Continuous Integration**: Your PR will run tests automatically via GitHub Actions. Ensure they all pass.

---

## Issues and Discussions

- **Bug Reports**: Please open an issue with a clear description, steps to reproduce, and expected vs. actual behavior.
- **Feature Requests**: Use issues to propose new features. Include use cases and potential designs.

---

## License and Attribution

By contributing, you agree that your work will be licensed under the project's [MIT License](LICENSE). Please attribute any third-party code per its license.

---

Thank you for helping improve this project! We appreciate your time and expertise. 😊
