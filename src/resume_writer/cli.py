"""Command-line entry point."""

from __future__ import annotations

import argparse

from . import config
from .graph import ResumeWriter
from .io import read_file, write_output


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="resume-writer",
        description="Multi-agent resume generator (LangGraph council of experts).",
    )
    parser.add_argument(
        "--profile",
        default=config.DEFAULT_PROFILE_PATH,
        help=f"Path to the candidate profile markdown (default: {config.DEFAULT_PROFILE_PATH})",
    )
    parser.add_argument(
        "--job-description",
        default=config.DEFAULT_JD_PATH,
        help=f"Path to the job description markdown (default: {config.DEFAULT_JD_PATH})",
    )
    parser.add_argument(
        "--output",
        default=config.DEFAULT_OUTPUT_PATH,
        help=f"Path to write the generated resume (default: {config.DEFAULT_OUTPUT_PATH})",
    )
    return parser


def main(argv: list[str] | None = None) -> None:
    args = build_parser().parse_args(argv)

    profile = read_file(args.profile)
    job_description = read_file(args.job_description)

    agent = ResumeWriter()
    resume = agent.invoke(profile, job_description)

    write_output(args.output, resume)
    print(f"Resume written to {args.output}")


if __name__ == "__main__":
    main()
