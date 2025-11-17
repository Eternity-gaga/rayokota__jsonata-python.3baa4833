# this file is *not* meant to cover or endorse the use of nox or pytest or
# testing in general,
#
#  It's meant to show the use of:
#
#  - check-manifest
#     confirm items checked into vcs are in your sdist
#  - readme_renderer (when using a reStructuredText README)
#     confirms your long_description will render correctly on PyPI.
#
#  and also to help confirm pull requests to this project.

import nox
import os

nox.options.sessions = ["lint"]

# Define the minimal nox version required to run
nox.options.needs_version = ">= 2024.3.2"


@nox.session
def lint(session):
    """Run linting checks on the codebase"""
    session.install("flake8", "black", "isort")
    session.run("flake8", "jsonata/", "tests/")
    session.run("black", "--check", "jsonata/", "tests/")
    session.run("isort", "--check", "jsonata/", "tests/")


@nox.session
def build_and_check_dists(session):
    """Build source and wheel distributions and check them for common issues"""
    session.install("build", "check-manifest", "readme_renderer[md]", "twine")
    
    # Build the distributions
    session.run("python", "-m", "build")
    
    # Check the manifest
    session.run("check-manifest")
    
    # Check the README renders correctly
    session.run("python", "setup.py", "check", "-m", "-s")
    
    # Check the distributions with twine
    session.run("twine", "check", "dist/*")


@nox.session(python=["3.9", "3.10", "3.11", "3.12"])
def tests(session):
    session.install("pytest")
    session.install("pytest-asyncio")
    build_and_check_dists(session)

    generated_files = os.listdir("dist/")
    generated_sdist = os.path.join("dist/", generated_files[1])

    session.install(generated_sdist)

    session.run("python", "tests/generate.py")
    session.run("py.test", "tests/", *session.posargs)
